import java.io.IOException;
import java.nio.file.*;
import java.time.LocalDate;
import java.util.*;
import java.util.stream.Collectors;
import javafx.animation.KeyFrame;
import javafx.animation.Timeline;
import javafx.application.Preloader;
import javafx.geometry.Bounds;
import javafx.scene.Node;
import javafx.scene.Parent;
import javafx.scene.control.*;
import javafx.stage.Stage;
import javafx.stage.Window;
import javafx.util.Duration;

import static java.nio.charset.StandardCharsets.UTF_8;
import static java.nio.file.StandardCopyOption.*;

/** Companion for the project's unmodified inventory lab only. Runs on the FX thread. */
public final class InventoryPreloader extends Preloader {
    private static final String TITLE = "Settings Window · JavaFX";
    private static final String SEP = " › ";
    private final List<Map<String, Object>> rows = new ArrayList<>();
    private final Map<List<String>, List<Control>> controls = new HashMap<>();
    private final Map<Node, Label> captions = new IdentityHashMap<>();
    private final Map<String, Tab> tabs = new LinkedHashMap<>();
    private Timeline pulse;
    private Path directory;
    private String previous;

    @Override public void start(Stage unused) {}

    @Override public void handleStateChangeNotification(StateChangeNotification change) {
        if (change.getType() != StateChangeNotification.Type.BEFORE_START ||
                change.getApplication() == null || change.getApplication().getClass() != FxPlayground.class) return;
        String location = System.getenv("OBJECT_STUDIO_INVENTORY_SESSION");
        if (location == null || System.getenv("OBJECT_STUDIO_FIXTURE_ACTION") != null ||
                System.getenv("OBJECT_STUDIO_FIXTURE_DATA") != null) return;
        directory = Path.of(location);
        if (!Files.isDirectory(directory, LinkOption.NOFOLLOW_LINKS)) return;
        pulse = new Timeline(new KeyFrame(Duration.millis(125), event -> tick()));
        pulse.setCycleCount(Timeline.INDEFINITE);
        pulse.play();
    }

    private void tick() {
        List<Stage> matches = Window.getWindows().stream().filter(Stage.class::isInstance)
                .map(Stage.class::cast).filter(w -> TITLE.equals(w.getTitle())).collect(Collectors.toList());
        try {
            if (matches.size() != 1) {
                Files.deleteIfExists(directory.resolve("preloader.json"));
                previous = null;
                return;
            }
            Stage stage = matches.get(0);
            collect(stage);
            Path request = directory.resolve("action.req");
            String token = null;
            boolean accepted = false;
            if (Files.isRegularFile(request, LinkOption.NOFOLLOW_LINKS)) {
                List<String> encoded = Files.readAllLines(request, UTF_8);
                Files.delete(request);
                if (encoded.size() == 7 || encoded.size() == 8) {
                    String[] fields = encoded.stream().map(s -> new String(Base64.getDecoder().decode(s), UTF_8))
                            .toArray(String[]::new);
                    if (fields[6].matches("[a-f0-9]{32}")) {
                        token = fields[6];
                        try {
                            accepted = execute(stage, fields);
                        } catch (IllegalArgumentException | java.time.DateTimeException invalid) {
                            accepted = false;
                        }
                        collect(stage);
                    }
                }
            }
            String json = encode(rows);
            if (!json.equals(previous) || token != null) {
                publish("preloader.json", json);
                previous = json;
            }
            if (token != null) publish(token + ".reply", accepted ? "ok" : "rejected");
        } catch (IOException | RuntimeException failure) {
            pulse.stop();
            failure.printStackTrace();
            try { Files.deleteIfExists(directory.resolve("preloader.json")); }
            catch (IOException cleanup) { cleanup.printStackTrace(); }
        }
    }

    private void publish(String name, String value) throws IOException {
        Path tmp = directory.resolve(name + ".tmp");
        Files.writeString(tmp, value, UTF_8);
        Files.move(tmp, directory.resolve(name), ATOMIC_MOVE, REPLACE_EXISTING);
    }

    private void collect(Stage stage) {
        rows.clear();
        controls.clear();
        captions.clear();
        tabs.clear();
        rows.add(Map.of("role", "window", "fields", Map.of("bounds",
                List.of(stage.getX(), stage.getY(), stage.getWidth(), stage.getHeight()))));
        walk(stage.getScene().getRoot(), "", "", true);
    }

    private void walk(Node node, String path, String panel, boolean visible) {
        if (node == null) return;
        visible &= node.isVisible();
        // Follow logical contents, never the skins (e.g. the ListView inside ComboBox).
        if (node instanceof TabPane) {
            for (Tab tab : ((TabPane) node).getTabs()) {
                String child = path.isEmpty() ? tab.getText() : path + SEP + tab.getText();
                if (tabs.put(child, tab) != null) throw new IllegalStateException("Ambiguous tab");
                rows.add(Map.of("role", "tabitem", "tab", child, "label", tab.getText(),
                        "fields", Map.of("visible", visible, "enabled", !tab.isDisable(),
                                "selected", visible && tab.isSelected())));
                walk(tab.getContent(), child, panel, visible && tab.isSelected());
            }
        } else if (node instanceof SplitPane) {
            for (Node item : ((SplitPane) node).getItems()) walk(item, path, panel, visible);
        } else if (node instanceof ScrollPane) {
            walk(((ScrollPane) node).getContent(), path, panel, visible);
        } else if (node instanceof Control) {
            if (node instanceof Label && ((Label) node).getLabelFor() != null) return;
            Control control = (Control) node;
            String role = role(control);
            if (role == null) return;
            Label caption = captions.get(control);
            String name = caption != null ? caption.getText() : control.getAccessibleText();
            String source = caption == null ? "accessible_text" : "label_for";
            if ((name == null || name.isBlank()) && node instanceof Labeled) {
                name = ((Labeled) node).getText();
                source = "text";
            }
            if ((name == null || name.isBlank()) && node instanceof TextInputControl) {
                name = ((TextInputControl) node).getPromptText();
                source = "prompt_text";
            }
            if (name == null || name.isBlank()) {
                name = control.getId();
                source = "id";
            }
            if (name == null || name.isBlank()) {
                name = control.getClass().getSimpleName();
                source = "class";
            }
            if (node instanceof TitledPane) panel = name;
            Map<String, Object> fields = state(control);
            fields.put("label_source", source);
            fields.put("visible", visible);
            fields.put("enabled", !control.isDisabled());
            fields.put("class", control.getClass().getName());
            if (caption != null && caption.getTooltip() != null)
                fields.put("caption_tooltip", caption.getTooltip().getText());
            Bounds box = visible ? node.localToScreen(node.getBoundsInLocal()) : null;
            if (box != null && box.getWidth() > 0 && box.getHeight() > 0)
                fields.put("bounds", List.of(box.getMinX(), box.getMinY(), box.getWidth(), box.getHeight()));
            rows.add(Map.of("role", role, "tab", path, "panel", panel, "label", name, "fields", fields));
            if (visible) controls.computeIfAbsent(List.of(path, panel, name, role), k -> new ArrayList<>()).add(control);
            if (node instanceof TitledPane) {
                TitledPane group = (TitledPane) node;
                walk(group.getContent(), path, panel, visible && group.isExpanded());
            }
        } else if (node instanceof Parent) {
            List<Node> children = ((Parent) node).getChildrenUnmodifiable();
            for (Node child : children) if (child instanceof Label) {
                Label caption = (Label) child;
                if (caption.getLabelFor() != null) captions.put(caption.getLabelFor(), caption);
            }
            for (int i = 0; i < children.size(); i++) {
                Node child = children.get(i);
                // The lab renders a static caption directly before the named temperature label.
                if (child instanceof Label && i + 1 < children.size() && children.get(i+1) instanceof Label &&
                        ((Label) child).getText().equals(children.get(i+1).getAccessibleText())) continue;
                walk(child, path, panel, visible);
            }
        }
    }

    private static String role(Control c) {
        if (c instanceof ProgressIndicator) return "progressbar";
        if (c instanceof Label) return "label";
        if (c instanceof TextInputControl) return "textbox";
        if (c instanceof CheckBox) return "checkbox";
        if (c instanceof RadioButton) return "radio";
        if (c instanceof ToggleButton) return "toggle";
        if (c instanceof Button) return "button";
        if (c instanceof Slider) return "slider";
        if (c instanceof Spinner) return "spinbox";
        if (c instanceof DatePicker) return "date";
        if (c instanceof ComboBox) return "combobox";
        if (c instanceof ListView) return "list";
        if (c instanceof TableView) return "table";
        if (c instanceof TreeView) return "tree";
        if (c instanceof TitledPane) return "group";
        return null;
    }

    private static Map<String, Object> state(Control c) {
        Map<String, Object> data = new LinkedHashMap<>();
        if (c instanceof ProgressIndicator && !((ProgressIndicator) c).isIndeterminate())
            data.put("value", ((ProgressIndicator) c).getProgress());
        if (c instanceof ToggleButton) data.put("display_text", ((ToggleButton) c).getText());
        for (String key : List.of("unit_selector", "unit_for", "measurement_unit", "validation_state",
                "background", "foreground", "border")) {
            Object value = c.getProperties().get(key);
            if (value instanceof String) data.put(key, value);
        }
        if (c.getTooltip() != null) data.put("tooltip", c.getTooltip().getText());
        if (c instanceof Labeled) data.put("value", ((Labeled) c).getText());
        if (c instanceof TextInputControl) {
            data.put("value", ((TextInputControl) c).getText());
            data.put("read_only", !((TextInputControl) c).isEditable());
        }
        if (c instanceof CheckBox) data.put("selected", ((CheckBox) c).isSelected());
        if (c instanceof ToggleButton) data.put("selected", ((ToggleButton) c).isSelected());
        if (c instanceof DatePicker) data.put("value", Objects.toString(((DatePicker) c).getValue(), ""));
        if (c instanceof Slider) {
            Slider s = (Slider) c;
            data.put("value", s.getValue());
            data.put("minimum", s.getMin());
            data.put("maximum", s.getMax());
        }
        if (c instanceof Spinner) {
            Spinner<?> spinner = (Spinner<?>) c;
            data.put("value", spinner.getValue());
            data.put("read_only", !spinner.isEditable());
            if (spinner.getValueFactory() instanceof SpinnerValueFactory.IntegerSpinnerValueFactory) {
                var range = (SpinnerValueFactory.IntegerSpinnerValueFactory) spinner.getValueFactory();
                data.put("minimum", range.getMin());
                data.put("maximum", range.getMax());
            }
        }
        if (c instanceof ComboBox) {
            ComboBox<?> combo = (ComboBox<?>) c;
            choices(data, combo.getItems(), combo.getSelectionModel().getSelectedItem());
            if (combo.getItems().size() > combo.getVisibleRowCount()) data.put("control_variant", "comboboxlist");
        }
        if (c instanceof ListView) {
            ListView<?> list = (ListView<?>) c;
            choices(data, list.getItems(), list.getSelectionModel().getSelectedItem());
        }
        if (c instanceof TableView) {
            TableView<?> table = (TableView<?>) c;
            var columns = table.getVisibleLeafColumns();
            data.put("headers", columns.stream().map(column -> column.getText()).collect(Collectors.toList()));
            data.put("rows", table.getItems().size());
            data.put("columns", columns.size());
            data.put("table_visible", true);
            List<Object> cells = new ArrayList<>();
            for (int r = 0; r < table.getItems().size(); r++)
                for (int col = 0; col < columns.size(); col++)
                    cells.add(Map.of("row", r, "column", col, "label", Objects.toString(columns.get(col).getCellData(r), "")));
            data.put("cells", cells);
        }
        if (c instanceof TreeView) {
            TreeView<?> tree = (TreeView<?>) c;
            Map<String, TreeItem<?>> nodes = treeNodes(tree);
            List<String> expanded = new ArrayList<>();
            String selected = null;
            for (var entry : nodes.entrySet()) {
                if (entry.getValue().isExpanded()) expanded.add(entry.getKey());
                if (entry.getValue() == tree.getSelectionModel().getSelectedItem()) selected = entry.getKey();
            }
            choices(data, new ArrayList<>(nodes.keySet()), selected);
            data.put("expanded", expanded);
        }
        return data;
    }

    private static void choices(Map<String, Object> data, List<?> options, Object selected) {
        data.put("options", options);
        data.put("options_coverage", "complete");
        data.put("selection", selected == null ? List.of() : List.of(selected));
    }

    private static Map<String, TreeItem<?>> treeNodes(TreeView<?> tree) {
        Map<String, TreeItem<?>> result = new LinkedHashMap<>();
        visit(tree.getRoot(), "", result);
        return result;
    }

    private static void visit(TreeItem<?> node, String parent, Map<String, TreeItem<?>> result) {
        String path = parent.isEmpty() ? node.getValue().toString() : parent + SEP + node.getValue();
        if (result.put(path, node) != null) throw new IllegalStateException("Ambiguous tree path");
        for (TreeItem<?> child : node.getChildren()) visit(child, path, result);
    }

    private boolean execute(Stage stage, String[] f) {
        if (!TITLE.equals(f[0])) return false;
        String action = f[4], value = f[5];
        if (action.equals("focus")) {
            stage.toFront();
            stage.requestFocus();
            return true;
        }
        if (action.equals("navigate")) {
            Tab target = tabs.get(f[2]);
            if (target == null || target.isDisable()) return false;
            for (var entry : tabs.entrySet()) {
                if (f[2].equals(entry.getKey()) || f[2].startsWith(entry.getKey() + SEP)) {
                    Tab tab = entry.getValue();
                    tab.getTabPane().getSelectionModel().select(tab);
                }
            }
            stage.getScene().getRoot().applyCss();
            stage.getScene().getRoot().layout();
            return target.isSelected();
        }
        if (f.length != 8) return false;
        List<Control> found = controls.get(List.of(f[7], f[1], f[2], f[3]));
        if (found == null || found.size() != 1 || found.get(0).isDisabled()) return false;
        Control c = found.get(0);
        if (c instanceof TextInputControl && (action.equals("text") || action.equals("clear"))) {
            TextInputControl input = (TextInputControl) c;
            if (!input.isEditable()) return false;
            String expected = action.equals("clear") ? "" : value;
            input.setText(expected);
            return expected.equals(input.getText());
        }
        if (c instanceof CheckBox && (action.equals("check") || action.equals("uncheck"))) {
            CheckBox check = (CheckBox) c;
            boolean expected = action.equals("check");
            if (check.isSelected() != expected) check.fire();
            return check.isSelected() == expected;
        }
        if (c instanceof ButtonBase && action.equals("click")) {
            ((ButtonBase) c).fire();
            return true;
        }
        if (c instanceof Slider && action.equals("value")) {
            Slider slider = (Slider) c;
            double number = Double.parseDouble(value);
            if (!Double.isFinite(number) || number < slider.getMin() || number > slider.getMax()) return false;
            slider.setValue(number);
            return slider.getValue() == number;
        }
        if (c instanceof DatePicker && action.equals("value")) {
            DatePicker picker = (DatePicker) c;
            LocalDate date = LocalDate.parse(value);
            picker.setValue(date);
            return date.equals(picker.getValue());
        }
        if (c instanceof Spinner && ((Spinner<?>) c).isEditable()) {
            var factory = ((Spinner<?>) c).getValueFactory();
            if (!(factory instanceof SpinnerValueFactory.IntegerSpinnerValueFactory)) return false;
            var spin = (SpinnerValueFactory.IntegerSpinnerValueFactory) factory;
            if (action.equals("increment")) spin.increment(1);
            else if (action.equals("decrement")) spin.decrement(1);
            else if (action.equals("value")) {
                int n = Integer.parseInt(value);
                if (n < spin.getMin() || n > spin.getMax()) return false;
                spin.setValue(n);
            } else return false;
            return true;
        }
        if (c instanceof ComboBox && action.equals("select")) {
            ComboBox<?> combo = (ComboBox<?>) c;
            if (Collections.frequency(combo.getItems(), value) != 1) return false;
            combo.getSelectionModel().select(combo.getItems().indexOf(value));
            return value.equals(combo.getValue());
        }
        if (c instanceof ListView && action.equals("select")) {
            ListView<?> list = (ListView<?>) c;
            if (Collections.frequency(list.getItems(), value) != 1) return false;
            int index = list.getItems().indexOf(value);
            list.getSelectionModel().clearAndSelect(index);
            list.scrollTo(index);
            return value.equals(list.getSelectionModel().getSelectedItem());
        }
        if (c instanceof TreeView) return treeAction((TreeView<?>) c, action, value);
        return false;
    }

    private static <T> boolean treeAction(TreeView<T> tree, String action, String path) {
        TreeItem<?> item = treeNodes(tree).get(path);
        if (item == null) return false;
        if (action.equals("expand") || action.equals("collapse")) {
            if (item.isLeaf()) return false;
            item.setExpanded(action.equals("expand"));
            return true;
        }
        if (!action.equals("select")) return false;
        for (TreeItem<?> parent = item.getParent(); parent != null; parent = parent.getParent())
            parent.setExpanded(true);
        for (int row = 0; row < tree.getExpandedItemCount(); row++) {
            if (tree.getTreeItem(row) == item) {
                tree.getSelectionModel().clearAndSelect(row);
                tree.scrollTo(row);
                return tree.getSelectionModel().getSelectedItem() == item;
            }
        }
        return false;
    }

    private static String encode(Object value) {
        if (value instanceof Map) {
            StringJoiner join = new StringJoiner(",", "{", "}");
            ((Map<?, ?>) value).forEach((key, item) -> join.add(encode(key) + ":" + encode(item)));
            return join.toString();
        }
        if (value instanceof Iterable) {
            StringJoiner join = new StringJoiner(",", "[", "]");
            for (Object item : (Iterable<?>) value) join.add(encode(item));
            return join.toString();
        }
        if (value == null || value instanceof Number || value instanceof Boolean) return String.valueOf(value);
        StringBuilder out = new StringBuilder("\"");
        for (char ch : value.toString().toCharArray()) {
            if (ch == '"' || ch == '\\') out.append('\\').append(ch);
            else if (ch < 32) out.append(String.format("\\u%04x", (int) ch));
            else out.append(ch);
        }
        return out.append('"').toString();
    }
}
