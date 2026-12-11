import java.awt.*;
import javax.swing.*;
import javax.swing.border.LineBorder;
import javax.swing.table.DefaultTableModel;
import javax.swing.table.TableRowSorter;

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
    private final Canvas canvas = new Canvas();

    private Playground() {
        for (int i = 0; i < choices.length; i++) {
            choices[i] = String.format("Örnek %02d · Long multi word inventory option", i + 1);
        }
        options = new JComboBox<>(choices);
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
        row(panel, "", button("Apply", () -> status.setText("Applied: " + name.getText())));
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
        JLabel color = new JLabel("Foreground sample");
        color.setForeground(new Color(0x265bbc));
        row(panel, "", color);
        row(panel, "", button("Apply", () -> color.setFont(
            color.getFont().deriveFont(((Number) fontSize.getValue()).floatValue()))));
        return panel;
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
        row(panel, "Numeric Value", number);
        JTextField disabled = new JTextField("Disabled example", 18);
        disabled.setEnabled(false);
        row(panel, "Disabled Field", disabled);
        JTextField readOnly = new JTextField("Read-only example", 18);
        readOnly.setEditable(false);
        row(panel, "Read-only Field", readOnly);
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
        JLabel sample = (JLabel) ((JPanel) tabs.getComponentAt(1)).getComponent(2);
        sample.setFont(UIManager.getFont("Label.font"));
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

    private static JPanel section(String title) {
        JPanel panel = new JPanel();
        panel.setLayout(new BoxLayout(panel, BoxLayout.Y_AXIS));
        panel.setBorder(BorderFactory.createEmptyBorder(10, 14, 10, 14));
        named(panel, title);
        return panel;
    }

    private static void row(JPanel panel, String label, JComponent control) {
        control.setAlignmentX(Component.LEFT_ALIGNMENT);
        if (label.isEmpty()) {
            panel.add(control);
            return;
        }
        JPanel line = new JPanel(new FlowLayout(FlowLayout.LEFT));
        line.setAlignmentX(Component.LEFT_ALIGNMENT);
        JLabel caption = new JLabel(label);
        caption.setLabelFor(control);
        if (!(control instanceof JScrollPane)) named(control, label);
        line.add(caption);
        line.add(control);
        panel.add(line);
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
