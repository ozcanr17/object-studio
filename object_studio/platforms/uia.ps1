$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = [Text.Encoding]::UTF8
[Console]::OutputEncoding = New-Object Text.UTF8Encoding($false)
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, WindowsBase

function Value($value) { @{status='supported'; value=$value; source='Windows UI Automation'} }
function Failure { @{status='unavailable'; source='Windows UI Automation'} }
function Pattern($node, $id) {
    $instance = $null
    if ($node.TryGetCurrentPattern($id, [ref]$instance)) { $instance }
}

function Visit($node, [int]$parent, [int]$depth) {
    if ($depth -gt 32 -or $rows.Count -ge 6000) { throw 'Accessibility tree exceeded the scan limit.' }
    $current = $node.Current
    if ($current.ProcessId -ne $request.pid) { return }
    $role = $current.ControlType.ProgrammaticName.Replace('ControlType.', '')
    $props = @{
        enabled=(Value ($node.GetCurrentPropertyValue([Windows.Automation.AutomationElement]::IsEnabledProperty, $true)))
        class=(Value $current.ClassName)
    }
    if ($props.enabled.value -isnot [bool]) { $props.enabled = Failure }
    $offscreen = $node.GetCurrentPropertyValue([Windows.Automation.AutomationElement]::IsOffscreenProperty, $true)
    if ($offscreen -is [bool]) { $props.visible = Value (-not $offscreen) }
    else { $props.visible = Failure }
    $field = Pattern $node ([Windows.Automation.ValuePattern]::Pattern)
    if ($field) {
        $props.value = Value $field.Current.Value
        $props.read_only = Value $field.Current.IsReadOnly
    } elseif ($role -eq 'Edit' -or $role -eq 'Document') {
        $content = Pattern $node ([Windows.Automation.TextPattern]::Pattern)
        if ($content) { $props.value = Value ($content.DocumentRange.GetText(65536)) }
    } elseif ($role -eq 'Text') {
        $props.value = Value $current.Name
        $props.read_only = Value $true
    }
    $range = Pattern $node ([Windows.Automation.RangeValuePattern]::Pattern)
    if ($range) {
        $props.value = Value $range.Current.Value
        $props.read_only = Value $range.Current.IsReadOnly
    }
    $item = Pattern $node ([Windows.Automation.SelectionItemPattern]::Pattern)
    if ($item) { $props.selected = Value $item.Current.IsSelected }
    $toggle = Pattern $node ([Windows.Automation.TogglePattern]::Pattern)
    if ($toggle) {
        if ($toggle.Current.ToggleState -eq 'Indeterminate') { $props.selected = @{status='unknown'; source='Indeterminate toggle'} }
        else { $props.selected = Value ($toggle.Current.ToggleState -eq 'On') }
    }
    $selection = Pattern $node ([Windows.Automation.SelectionPattern]::Pattern)
    if ($selection) {
        $names = @($selection.Current.GetSelection() | ForEach-Object {
            if ($_.Current.ProcessId -eq $request.pid) { $_.Current.Name }
        })
        $props.selection = Value $names
    }
    $grid = Pattern $node ([Windows.Automation.GridPattern]::Pattern)
    if ($grid) {
        $rowCount = $grid.Current.RowCount
        $columnCount = $grid.Current.ColumnCount
        $props.rows = Value $rowCount
        $props.columns = Value $columnCount
        if ($role -in @('Table', 'DataGrid')) {
            $items = New-Object 'System.Collections.Generic.List[object]'
            $missing = 0
            for ($i = 0; $i -lt $rowCount -and ($items.Count + $missing) -lt 500; $i++) {
                for ($j = 0; $j -lt $columnCount -and ($items.Count + $missing) -lt 500; $j++) {
                    try {
                        $element = $grid.GetItem($i, $j)
                        if ($element -and $element.Current.ProcessId -eq $request.pid) {
                            $items.Add(@{label=$element.Current.Name; row=$i; column=$j; role='cell'})
                        } else { $missing++ }
                    } catch { $missing++ }
                }
            }
            if ($items.Count) { $props.cells = Value ($items.ToArray()) }
            if ($missing -or $rowCount * $columnCount -gt 500) { $props.cell_access = Failure }
        }
    }
    $cell = Pattern $node ([Windows.Automation.GridItemPattern]::Pattern)
    if ($cell) {
        $props.row = Value $cell.Current.Row
        $props.column = Value $cell.Current.Column
    }
    $bounds = $current.BoundingRectangle
    $rect = $null
    if (-not $bounds.IsEmpty -and $bounds.Width -gt 0 -and $bounds.Height -gt 0) {
        $rect = @($bounds.X, $bounds.Y, $bounds.Width, $bounds.Height)
    }
    $index = $rows.Count
    $helpText = $current.HelpText
    $key = if ($helpText -match '^os-fixture:([\w.-]+)$') { $Matches[1] } else { '' }
    $labeledBy = $current.LabeledBy
    $captionId = if ($labeledBy -and $labeledBy.Current.ProcessId -eq $request.pid) {
        $labeledBy.GetRuntimeId() -join '.'
    } else { '' }
    $rows.Add(@{parent=$parent; depth=$depth; role=$role; label=$current.Name; rect=$rect;
                focused=$current.HasKeyboardFocus; props=$props; key=$key;
                runtime_id=($node.GetRuntimeId() -join '.'); caption_id=$captionId})
    if ($grid -and $role -in @('Table', 'DataGrid') -and $props.cells -and !$props.cell_access) {
        return
    }
    $child = $walker.GetFirstChild($node)
    while ($null -ne $child) {
        Visit $child $index ($depth + 1)
        $child = $walker.GetNextSibling($child)
    }
}

try {
    $request = [Console]::ReadLine() | ConvertFrom-Json
    $root = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]([long]$request.hwnd))
    if ($root.Current.ProcessId -ne $request.pid) { throw 'The fixture process no longer owns this window.' }
    $walker = [Windows.Automation.TreeWalker]::RawViewWalker
    $rows = New-Object 'System.Collections.Generic.List[object]'
    Visit $root -1 0
    [Console]::WriteLine((ConvertTo-Json -InputObject $rows.ToArray() -Depth 10 -Compress))
} catch {
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}
