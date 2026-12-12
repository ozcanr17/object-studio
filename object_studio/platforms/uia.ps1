$ErrorActionPreference = 'Stop'
[Console]::InputEncoding = [Text.Encoding]::UTF8
[Console]::OutputEncoding = New-Object Text.UTF8Encoding($false)

function Value($value) { @{status='supported'; value=$value; source='Windows UI Automation'} }
function Failure { @{status='unavailable'; source='Windows UI Automation'} }
function Pattern($node, $id) {
    $instance = $null
    if ($node.TryGetCurrentPattern($id, [ref]$instance)) { $instance }
}

function NativeValue($item) {
    if ($null -eq $item) { return $null }
    if ($item -is [Windows.Automation.AutomationElement]) {
        if ($item.Current.ProcessId -ne $request.pid) { return @{scope='outside_fixture'} }
        return @{runtime_id=($item.GetRuntimeId() -join '.')}
    }
    if ($item -is [Array]) {
        $values = New-Object 'System.Collections.Generic.List[object]'
        foreach ($entry in $item) { $values.Add((NativeValue $entry)) }
        return ,$values.ToArray()
    }
    if ($item -is [Windows.Rect]) {
        if ($item.IsEmpty) { return $null }
        return @{x=$item.X; y=$item.Y; width=$item.Width; height=$item.Height}
    }
    if ($item -is [Windows.Point]) {
        if ([double]::IsNaN($item.X) -or [double]::IsNaN($item.Y)) { return $null }
        return @{x=$item.X; y=$item.Y}
    }
    if ($item -is [IntPtr]) { return $item.ToInt64() }
    if ($item -is [Globalization.CultureInfo]) { return $item.Name }
    if ($item -is [Windows.Automation.AutomationIdentifier]) { return $item.ProgrammaticName }
    if ($item -is [enum]) { return $item.ToString() }
    if ($item -is [double] -and ([double]::IsNaN($item) -or [double]::IsInfinity($item))) {
        throw 'The provider returned a non-finite number.'
    }
    if ($item -is [string] -or $item -is [ValueType]) { return $item }
    throw 'Unexpected UI Automation property type.'
}

function NativeProperties($node) {
    $properties = @{}
    foreach ($id in @($baseProperties) + @($node.GetSupportedProperties())) {
        $name = $id.ProgrammaticName
        if ($properties.ContainsKey($name)) { continue }
        try {
            if ($name.StartsWith('AutomationElementIdentifiers.')) {
                $item = $node.GetCachedPropertyValue($id, $true)
            } else {
                $item = $node.GetCurrentPropertyValue($id, $true)
            }
            if ([object]::ReferenceEquals($item, [Windows.Automation.AutomationElement]::NotSupported)) {
                $properties[$name] = @{status='unsupported'; source='Windows UI Automation'}
            } else {
                # Primitive UIA fields and runtime IDs already have their JSON type.
                if ($item -isnot [string] -and $item -isnot [bool] -and
                    $item -isnot [int] -and $item -isnot [int[]]) {
                    $item = NativeValue $item
                }
                $properties[$name] = @{status='supported'; value=$item; source='Windows UI Automation'}
            }
        } catch {
            $properties[$name] = Failure
        }
    }
    $properties['SupportedPatterns'] = Value @($node.GetSupportedPatterns() | ForEach-Object { $_.ProgrammaticName })
    return $properties
}

function Visit($node, [int]$parent, [int]$depth) {
    if ($depth -gt 32 -or $rows.Count -ge 6000) { throw 'Accessibility tree exceeded the scan limit.' }
    # Check ownership before asking for the full set of properties.
    if ($node.Current.ProcessId -ne $request.pid) { return }
    $node = $node.GetUpdatedCache($cache)
    $current = $node.Cached
    if ($current.ProcessId -ne $request.pid) { return }
    $role = $current.ControlType.ProgrammaticName.Replace('ControlType.', '')
    $props = @{
        enabled=(Value ($node.GetCachedPropertyValue([Windows.Automation.AutomationElement]::IsEnabledProperty, $true)))
        class=(Value $current.ClassName)
    }
    if ($props.enabled.value -isnot [bool]) { $props.enabled = Failure }
    $offscreen = $node.GetCachedPropertyValue([Windows.Automation.AutomationElement]::IsOffscreenProperty, $true)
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
        $props.minimum = Value $range.Current.Minimum
        $props.maximum = Value $range.Current.Maximum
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
                focused=$current.HasKeyboardFocus; props=$props; key=$key; help_text=$helpText;
                runtime_id=($node.GetRuntimeId() -join '.'); caption_id=$captionId;
                native_properties=(NativeProperties $node)})
    if ($grid -and $role -in @('Table', 'DataGrid') -and $props.cells -and !$props.cell_access) {
        return
    }
    $child = $walker.GetFirstChild($node)
    while ($null -ne $child) {
        Visit $child $index ($depth + 1)
        $child = $walker.GetNextSibling($child)
    }
}

function Snapshot($request) {
    $root = [Windows.Automation.AutomationElement]::FromHandle([IntPtr]([long]$request.hwnd))
    if ($root.Current.ProcessId -ne $request.pid) { throw 'The fixture process no longer owns this window.' }
    $rows = New-Object 'System.Collections.Generic.List[object]'
    Visit $root -1 0
    [Console]::WriteLine((ConvertTo-Json -InputObject $rows.ToArray() -Depth 10 -Compress))
}

try {
    Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, WindowsBase
    # Reuse only the query definition. Each walk reads new elements and properties.
    $walker = [Windows.Automation.TreeWalker]::RawViewWalker
    $cache = New-Object Windows.Automation.CacheRequest
    $baseProperties = @([Windows.Automation.AutomationElement].GetFields() | ForEach-Object {
        if ($_.IsStatic -and $_.FieldType -eq [Windows.Automation.AutomationProperty]) {
            $_.GetValue($null)
        }
    })
    foreach ($id in $baseProperties) { $cache.Add($id) }
    while ($null -ne ($line = [Console]::ReadLine())) {
        Snapshot ($line | ConvertFrom-Json)
    }
} catch {
    [Console]::WriteLine((ConvertTo-Json -InputObject @{error=$_.Exception.Message} -Compress))
    exit 1
}
