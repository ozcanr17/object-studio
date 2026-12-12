import java.awt.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.ArrayList;
import java.util.Base64;
import java.util.Objects;
import java.time.LocalDate;
import java.time.ZoneId;
import java.util.Date;
import javax.swing.*;
import javax.swing.border.LineBorder;
import javax.swing.plaf.basic.BasicComboPopup;
import javax.swing.table.DefaultTableModel;
import javax.swing.table.TableRowSorter;
import javax.swing.text.JTextComponent;

public final class Playground {
    private final JFrame main = new JFrame("Settings Window · Swing");
    private final JFrame secondary = new JFrame("Secondary Window · Swing");
    private final JTabbedPane tabs = new JTabbedPane();
    private final JTextField name = new JTextField(22);
    private final JTextArea description = new JTextArea(3, 22);
    private final JCheckBox enabled = new JCheckBox("Enabled");
    private final JRadioButton standard = new JRadioButton("Standard");
    private final JToggleButton toggle = new JToggleButton("Toggle");
    private final JTextField status = new JTextField(20);
    private final JComboBox<String> theme = new JComboBox<>(
        new String[]{"Dark Mode", "Light Mode", "System Default"});
    private final JSpinner fontSize = new JSpinner(new SpinnerNumberModel(12, 8, 36, 1));
    private final JSpinner delivery = new JSpinner(new SpinnerDateModel());
    private final JLabel colorSample = new JLabel("Foreground sample");
    private int colorIndex;
    private final String[] choices = new String[64];
    private final JComboBox<String> options;
    private final JList<String> list;
    private final JTextField filter = new JTextField(18);
    private final JLabel selection = new JLabel("No selection");
    private final JTextField number = new JTextField(18);
    private final JLabel validity = new JLabel("Valid");
    private final javax.swing.border.Border normalBorder = number.getBorder();
    private final Color normalText = number.getForeground();
    private final JTextField secondaryName = new JTextField(22);
    private final JLabel secondaryStatus = new JLabel("Ready");
    private final JPanel advanced = section("Advanced");
    private final JPanel dynamic = section("Panel B");
    private boolean advancedLoaded;
    private JTabbedPane advancedTabs;
    private final Canvas canvas = new Canvas();

    private Playground() {
        for (int i = 0; i < choices.length; i++) {
            choices[i] = String.format("Örnek %02d · Long multi word inventory option", i + 1);
        }
        options = new JComboBox<>(choices);
        options.setMaximumRowCount(12);
        if (options.getUI().getAccessibleChild(options, 0) instanceof BasicComboPopup
            && options.getItemCount() > options.getMaximumRowCount()) {
            options.getAccessibleContext().setAccessibleDescription("os-combobox-scrollable:true");
        }
        list = new JList<>(choices);
        named(tabs, "Settings sections");
        tabs.addTab("General", general());
        tabs.addTab("Appearance", appearance());
        tabs.addTab("Lists", lists());
        tabs.addTab("Validation", validation());
        tabs.addTab("Advanced", advanced);
        JPanel graphics = section("Graphics");
        row(graphics, "", canvas);
        row(graphics, "", button("Reset Shapes", canvas::reset));
        tabs.addTab("Graphics", graphics);
        tabs.addChangeListener(event -> {
            if (tabs.getSelectedComponent() == advanced && !advancedLoaded) loadAdvanced();
        });
        main.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        main.add(tabs);
        main.setSize(730, 525);
        main.setLocationByPlatform(true);
        JPanel details = section("Details");
        row(details, "Name", secondaryName);
        row(details, "", button("Apply", () -> secondaryStatus.setText(secondaryName.getText())));
        row(details, "", secondaryStatus);
        secondary.setContentPane(details);
        secondary.setSize(380, 210);
        secondary.setDefaultCloseOperation(JFrame.HIDE_ON_CLOSE);
        reset();
        String actionPath = System.getenv("OBJECT_STUDIO_FIXTURE_ACTION");
        if (actionPath != null) {
            Path request = Path.of(actionPath);
            new Timer(40, event -> pollAction(request)).start();
        }
    }

    private void pollAction(Path request) {
        java.util.List<String> lines;
        try {
            lines = Files.readAllLines(request, StandardCharsets.US_ASCII);
            Files.delete(request);
        } catch (IOException unavailable) {
            return;
        }
        if (lines.size() != 7) return;
        String[] fields;
        try {
            fields = lines.stream().map(line -> new String(Base64.getDecoder().decode(line), StandardCharsets.UTF_8))
                .toArray(String[]::new);
        } catch (IllegalArgumentException malformed) {
            return;
        }
        if (!fields[6].matches("[a-f0-9]{32}")) return;
        boolean result = applyInspectorAction(fields);
        Path temporary = request.resolveSibling(fields[6] + ".out");
        try {
            Files.writeString(temporary, result ? "ok" : "rejected");
            Files.move(temporary, request.resolveSibling(fields[6] + ".reply"), StandardCopyOption.ATOMIC_MOVE);
        } catch (IOException unavailable) {
            System.err.println("Fixture action reply could not be published.");
        }
    }

    private static String accessibleName(Component component) {
        return component.getAccessibleContext() == null ? null : component.getAccessibleContext().getAccessibleName();
    }

    private static void findVisible(Container root, String panel, String label, Class<?> type,
                                    java.util.List<Component> matches) {
        for (Component child : root.getComponents()) {
            if (!child.isShowing()) continue;
            if (type.isInstance(child) && child.isEnabled() && Objects.equals(accessibleName(child), label)) {
                Container ancestor = child.getParent();
                while (!panel.isEmpty() && ancestor != null && !panel.equals(accessibleName(ancestor))) {
                    ancestor = ancestor.getParent();
                }
                if (panel.isEmpty() || ancestor != null) matches.add(child);
            }
            if (child instanceof Container) findVisible((Container) child, panel, label, type, matches);
        }
    }

    private boolean applyInspectorAction(String[] fields) {
        JFrame window = fields[0].equals(main.getTitle()) ? main
            : fields[0].equals(secondary.getTitle()) ? secondary : null;
        if (window == null || !window.isShowing()) return false;
        if (fields[4].equals("navigate") && fields[3].equals("tabitem") && window == main) {
            String[] parts = fields[2].split(" › ", -1);
            JTabbedPane target = tabs;
            for (int part = 0; part < parts.length; part++) {
                int index = target.indexOfTab(parts[part]);
                if (index < 0) return false;
                target.setSelectedIndex(index);
                if (part + 1 < parts.length) {
                    if (target != tabs || target.getSelectedComponent() != advanced || advancedTabs == null) return false;
                    target = advancedTabs;
                }
            }
            return true;
        }
        Class<?> type;
        switch (fields[4] + ":" + fields[3]) {
            case "text:textbox": type = JTextComponent.class; break;
            case "clear:textbox": type = JTextComponent.class; break;
            case "click:button": type = JButton.class; break;
            case "click:checkbox": type = JCheckBox.class; break;
            case "click:radio": type = JRadioButton.class; break;
            case "click:toggle": type = JToggleButton.class; break;
            case "select:combobox": type = JComboBox.class; break;
            case "select:list": type = JList.class; break;
            case "check:checkbox":
            case "uncheck:checkbox": type = JCheckBox.class; break;
            case "value:spinbox":
            case "value:date": type = JSpinner.class; break;
            default: return false;
        }
        java.util.List<Component> matches = new ArrayList<>();
        findVisible(window.getContentPane(), fields[1], fields[2], type, matches);
        if (matches.size() != 1) return false;
        Component target = matches.get(0);
        if (target instanceof JTextComponent) {
            JTextComponent text = (JTextComponent) target;
            if (!text.isEditable()) return false;
            text.setText(fields[4].equals("clear") ? "" : fields[5]);
        } else if (target instanceof AbstractButton) {
            AbstractButton button = (AbstractButton) target;
            if (fields[4].equals("click") || button.isSelected() != fields[4].equals("check")) button.doClick(0);
        } else if (target instanceof JSpinner) {
            JSpinner spinner = (JSpinner) target;
            try {
                if (spinner.getModel() instanceof SpinnerDateModel && fields[3].equals("date")) {
                    spinner.setValue(date(fields[5]));
                } else if (spinner.getModel() instanceof SpinnerNumberModel && fields[3].equals("spinbox")) {
                    SpinnerNumberModel model = (SpinnerNumberModel) spinner.getModel();
                    int number = Integer.parseInt(fields[5]);
                    if (number < ((Number) model.getMinimum()).intValue()
                        || number > ((Number) model.getMaximum()).intValue()) return false;
                    model.setValue(number);
                } else return false;
            } catch (IllegalArgumentException | java.time.DateTimeException invalid) {
                return false;
            }
        } else {
            JComboBox<?> combo = target instanceof JComboBox ? (JComboBox<?>) target : null;
            JList<?> list = target instanceof JList ? (JList<?>) target : null;
            int count = combo != null ? combo.getItemCount() : list.getModel().getSize();
            int index = -1;
            for (int i = 0; i < count; i++) {
                Object option = combo != null ? combo.getItemAt(i) : list.getModel().getElementAt(i);
                if (fields[5].equals(option)) {
                    if (index >= 0) return false;
                    index = i;
                }
            }
            if (index < 0) return false;
            if (combo != null) combo.setSelectedIndex(index);
            else {
                list.setSelectedIndex(index);
                list.ensureIndexIsVisible(index);
            }
        }
        return true;
    }

    private static Date date(String value) {
        return Date.from(LocalDate.parse(value).atStartOfDay(ZoneId.systemDefault()).toInstant());
    }

    private JPanel general() {
        JPanel panel = section("General");
        row(panel, "Name", name);
        named(description, "Description");
        row(panel, "Description", new JScrollPane(description));
        row(panel, "", enabled);
        ButtonGroup group = new ButtonGroup();
        JRadioButton extended = new JRadioButton("Extended");
        group.add(standard);
        group.add(extended);
        row(panel, "", standard);
        row(panel, "", extended);
        row(panel, "", toggle);
        status.setEditable(false);
        row(panel, "Status", status);
        JButton apply = button("Apply", () -> status.setText("Applied: " + name.getText()));
        row(panel, "Apply changes", apply);
        named(apply, "Apply");
        row(panel, "", button("Reset", this::reset));
        row(panel, "", button("Open Secondary Window", () -> {
            secondary.setLocation(main.getX() + 90, main.getY() + 95);
            secondary.setVisible(true);
        }));
        return panel;
    }

    private JPanel appearance() {
        JPanel panel = section("Appearance");
        row(panel, "Theme", theme);
        row(panel, "Font Size", fontSize);
        delivery.setEditor(new JSpinner.DateEditor(delivery, "yyyy-MM-dd"));
        row(panel, "Delivery Date", delivery);
        colorSample.setOpaque(true);
        row(panel, "", colorSample);
        row(panel, "", button("Next color", () -> {
            colorIndex = (colorIndex + 1) % 5;
            applyAppearance();
        }));
        row(panel, "", button("Apply", this::applyAppearance));
        return panel;
    }

    private void applyAppearance() {
        int[] foregrounds = {0xffffff, 0x242018, 0xffffff, 0x242018, 0x242018};
        int[] backgrounds = {0xa52336, 0xffa347, 0x16734e, 0xf3d24a, 0xffffff};
        colorSample.setForeground(new Color(foregrounds[colorIndex]));
        colorSample.setBackground(new Color(backgrounds[colorIndex]));
        colorSample.setFont(colorSample.getFont().deriveFont(((Number) fontSize.getValue()).floatValue()));
        colorSample.getAccessibleContext().setAccessibleDescription(String.format(
            "os-colors:#%06x,#%06x", foregrounds[colorIndex], backgrounds[colorIndex]));
    }

    private JPanel lists() {
        JPanel panel = section("Lists");
        row(panel, "Inventory Option", options);
        named(list, "Inventory List");
        list.setVisibleRowCount(3);
        row(panel, "", new JScrollPane(list));
        list.addListSelectionListener(event ->
            selection.setText(list.isSelectionEmpty() ? "No selection" : list.getSelectedValue()));
        row(panel, "", selection);
        DefaultTableModel data = new DefaultTableModel(new String[]{"ID", "Name", "Category", "Value"}, 0) {
            @Override public boolean isCellEditable(int row, int column) { return false; }
        };
        for (int i = 1; i <= 40; i++) {
            data.addRow(new Object[]{i, "Inventory Item " + i, "Group " + (i % 4 + 1), i * 5});
        }
        JTable table = new JTable(data);
        named(table, "Inventory Table");
        table.getAccessibleContext().setAccessibleDescription("os-headers:[\"ID\",\"Name\",\"Category\",\"Value\"]");
        TableRowSorter<DefaultTableModel> sorter = new TableRowSorter<>(data);
        table.setRowSorter(sorter);
        row(panel, "Search Inventory", filter);
        filter.getDocument().addDocumentListener(new javax.swing.event.DocumentListener() {
            public void insertUpdate(javax.swing.event.DocumentEvent e) { apply(); }
            public void removeUpdate(javax.swing.event.DocumentEvent e) { apply(); }
            public void changedUpdate(javax.swing.event.DocumentEvent e) { apply(); }
            private void apply() { sorter.setRowFilter(RowFilter.regexFilter(
                "(?i)" + java.util.regex.Pattern.quote(filter.getText()))); }
        });
        JScrollPane scroll = new JScrollPane(table);
        scroll.setPreferredSize(new Dimension(565, 145));
        row(panel, "", scroll);
        return panel;
    }

    private JPanel validation() {
        JPanel panel = section("Validation");
        JLabel caption = row(panel, "Numeric Value", number);
        addTooltip(caption, "Number used by this validation example.");
        addTooltip(number, "Enter 1–9 digits (0–9). Signs and spaces are rejected.");
        JTextField disabled = new JTextField("Disabled example", 18);
        disabled.setEnabled(false);
        row(panel, "Disabled Field", disabled);
        JTextField readOnly = new JTextField("Read-only example", 18);
        readOnly.setEditable(false);
        row(panel, "Read-only Field", readOnly);
        JTextField reference = new JTextField(18);
        row(panel, "Reference Note", reference);
        named(reference, "Field");
        row(panel, "", validity);
        row(panel, "", button("Apply", this::validateNumber));
        row(panel, "", button("Reset", this::reset));
        return panel;
    }

    private void validateNumber() {
        boolean valid = number.getText().matches("[0-9]{1,9}");
        number.setBorder(valid ? normalBorder : new LineBorder(new Color(0xbc252f), 2));
        number.setForeground(valid ? normalText : new Color(0xbc252f));
        validity.setText(valid ? "Valid" : "Invalid · enter 1–9 digits");
    }

    private void loadAdvanced() {
        JPanel first = section("Panel A");
        row(first, "Name", new JTextField(18));
        row(advanced, "", first);
        row(advanced, "", dynamic);
        toggleDynamic();
        row(advanced, "", button("Remove / Recreate", this::toggleDynamic));
        JTabbedPane nested = new JTabbedPane();
        advancedTabs = nested;
        for (String title : new String[]{"Profiles", "Defaults"}) {
            JPanel page = section(title);
            row(page, "Mode", new JTextField(title, 18));
            nested.addTab(title, page);
        }
        row(advanced, "", nested);
        advancedLoaded = true;
    }

    private void toggleDynamic() {
        if (dynamic.getComponentCount() == 0) row(dynamic, "Name", new JTextField(18));
        else dynamic.removeAll();
        advanced.revalidate();
        advanced.repaint();
    }

    private void reset() {
        tabs.setSelectedIndex(0);
        name.setText("Sample");
        description.setText("");
        enabled.setSelected(true);
        standard.setSelected(true);
        toggle.setSelected(false);
        status.setText("Ready");
        theme.setSelectedIndex(2);
        fontSize.setValue(12);
        delivery.setValue(date("2026-01-15"));
        colorSample.setFont(UIManager.getFont("Label.font"));
        colorIndex = 0;
        applyAppearance();
        options.setSelectedIndex(0);
        list.clearSelection();
        filter.setText("");
        number.setText("12");
        validateNumber();
        advanced.removeAll();
        dynamic.removeAll();
        advancedLoaded = false;
        secondaryName.setText("Secondary");
        secondaryStatus.setText("Ready");
        secondary.setVisible(false);
        canvas.reset();
    }

    private static void named(JComponent control, String label) {
        control.setName(label);
        control.getAccessibleContext().setAccessibleName(label);
    }

    private static void addTooltip(JComponent component, String text) {
        component.setToolTipText(text);
        component.getAccessibleContext().setAccessibleDescription("os-tooltip:" + component.getToolTipText());
    }

    private static JPanel section(String title) {
        JPanel panel = new JPanel();
        panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));
        panel.setBorder(BorderFactory.createEmptyBorder(10, 14, 10, 14));
        named(panel, title);
        return panel;
    }

    private static JLabel row(JPanel panel, String label, JComponent control) {
        control.setAlignmentX(Component.LEFT_ALIGNMENT);
        if (label.isEmpty()) {
            panel.add(control);
            return null;
        }
        JPanel line = new JPanel(new FlowLayout(FlowLayout.LEFT));
        line.setAlignmentX(Component.LEFT_ALIGNMENT);
        JLabel caption = new JLabel(label);
        caption.setLabelFor(control);
        if (!(control instanceof JScrollPane)) named(control, label);
        line.add(caption);
        line.add(control);
        panel.add(line);
        return caption;
    }

    private static JButton button(String label, Runnable action) {
        JButton button = new JButton(label);
        button.addActionListener(event -> action.run());
        return button;
    }

    private static final class Canvas extends JPanel {
        private boolean alternate;
        Canvas() {
            named(this, "Geometry canvas");
            setPreferredSize(new Dimension(430, 210));
            setBackground(Color.WHITE);
            addMouseListener(new java.awt.event.MouseAdapter() {
                @Override public void mouseClicked(java.awt.event.MouseEvent event) {
                    alternate = !alternate;
                    repaint();
                }
            });
        }
        void reset() { alternate = false; repaint(); }
        @Override protected void paintComponent(Graphics graphics) {
            super.paintComponent(graphics);
            graphics.setColor(alternate ? Color.ORANGE : new Color(0x376bd0));
            graphics.fillOval(35, 37, 64, 64);
            graphics.setColor(new Color(0x298373));
            graphics.fillRect(145, 37, 64, 64);
            graphics.setColor(new Color(0xce8452));
            graphics.fillPolygon(new int[]{269, 235, 303}, new int[]{37, 101, 101}, 3);
        }
    }

    private static void require(boolean result, String behavior) {
        if (!result) throw new AssertionError(behavior);
    }

    private void selfTest() {
        require(main.isShowing(), "real Swing window");
        name.setText("Örnek"); description.setText("Type and clear"); description.setText("");
        require(name.getText().equals("Örnek") && description.getText().isEmpty(), "text");
        enabled.doClick(); require(!enabled.isSelected(), "checkbox");
        Component[] controls = ((JPanel) tabs.getComponentAt(0)).getComponents();
        ((JRadioButton) controls[4]).doClick();
        require(!standard.isSelected(), "radio");
        toggle.doClick(); require(toggle.isSelected(), "toggle");
        tabs.setSelectedIndex(2);
        options.showPopup();
        BasicComboPopup popup = (BasicComboPopup) options.getUI().getAccessibleChild(options, 0);
        JScrollBar scrollbar = ((JScrollPane) popup.getComponent(0)).getVerticalScrollBar();
        require(scrollbar.isVisible() && scrollbar.getVisibleAmount() < scrollbar.getMaximum(), "combo popup scrolling");
        options.hidePopup();
        options.setSelectedIndex(63);
        require(options.getSelectedItem().equals(choices[63]), "combo");
        list.setSelectedIndex(62); require(selection.getText().equals(choices[62]), "list");
        JTable table = (JTable) ((JScrollPane) ((JPanel) tabs.getComponentAt(2))
            .getComponent(4)).getViewport().getView();
        require(table.getRowCount() == 40 && table.getColumnCount() == 4, "table");
        filter.setText("Inventory Item 40");
        require(table.getRowCount() == 1 && table.getValueAt(0, 3).equals(200), "table filter");
        number.setText("invalid"); validateNumber();
        require(number.getBorder() instanceof LineBorder && validity.getText().startsWith("Invalid"), "validation");
        require(!advancedLoaded, "lazy");
        tabs.setSelectedIndex(4);
        require(advancedLoaded && dynamic.getComponentCount() == 1, "lazy creation");
        toggleDynamic(); require(dynamic.getComponentCount() == 0, "remove");
        toggleDynamic(); require(dynamic.getComponentCount() == 1, "recreate");
        secondary.setVisible(true); require(secondary.isShowing(), "second window");
        canvas.dispatchEvent(new java.awt.event.MouseEvent(canvas, java.awt.event.MouseEvent.MOUSE_CLICKED,
            0, 0, 30, 40, 1, false));
        require(canvas.alternate, "canvas click");
        reset();
        require(!advancedLoaded && !secondary.isVisible() && name.getText().equals("Sample")
            && enabled.isSelected() && standard.isSelected() && !toggle.isSelected()
            && validity.getText().equals("Valid") && !canvas.alternate, "reset");
        System.out.println("PASS Swing fixture oracle: window, text, checkbox, radio, toggle, combo, list, table, validation, lazy, canvas, reset");
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            Playground fixture = new Playground();
            fixture.main.setVisible(true);
            if (args.length > 0 && args[0].equals("--self-test")) {
                try { fixture.selfTest(); System.exit(0); }
                catch (AssertionError | RuntimeException error) {
                    error.printStackTrace();
                    System.exit(1);
                }
            }
        });
    }
}
