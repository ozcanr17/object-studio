import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.function.Predicate;

import javafx.application.Application;
import javafx.application.Platform;
import javafx.scene.AccessibleAttribute;
import javafx.scene.Node;
import javafx.scene.Parent;
import javafx.scene.control.*;
import javafx.stage.Stage;

/** Reads the inventory lab directly through public JavaFX APIs. */
public final class FxSceneProbe extends Application {
    @Override
    public void start(Stage stage) {
        new FxPlayground().start(stage);
        Platform.runLater(() -> {
            try {
                inspect(stage);
                stage.close();
            } catch (RuntimeException | AssertionError error) {
                error.printStackTrace();
                System.exit(1);
            }
        });
    }

    private static void inspect(Stage stage) {
        System.out.printf("Java %s · JavaFX %s%n", System.getProperty("java.version"),
                System.getProperty("javafx.runtime.version"));
        Map<String, List<Node>> scene = new LinkedHashMap<>();
        visit(stage.getScene().getRoot(), "Window", scene);
        scene.forEach((scope, nodes) -> System.out.println(scope + " · " + nodes.size() + " controls"));
        Label heading = unique(scene.get("Window"), Label.class, label -> label.getText().equals("Studio Inventory Lab"));
        expect("Studio Inventory Lab", heading.getText());

        String root = "Window / ";
        List<Node> general = scene.get(root + "General");
        TextField name = textField(general, "Name");
        expect("Sample", name.getText());
        expect("Sample", name.queryAccessibleAttribute(AccessibleAttribute.TEXT));
        expect(true, unique(general, CheckBox.class, control -> true).isSelected());
        expect(LocalDate.of(2026, 12, 12), unique(general, DatePicker.class, control -> true).getValue());
        expect(12, unique(general, Spinner.class, control -> true).getValue());
        name.setText("Changed during probe");
        expect("Changed during probe", name.queryAccessibleAttribute(AccessibleAttribute.TEXT));
        System.out.println("PASS live textbox (getText and accessible TEXT), caption, checkbox, date and spinner");

        List<Node> validation = scene.get(root + "Validation");
        expect("12", textField(validation, "Numeric Value").getText());
        expect(true, textField(validation, "Numeric Value").getTooltip().getText().contains("10–100"));
        expect(false, textField(validation, "Reference").isEditable());
        expect(true, textField(validation, "Disabled Field").isDisabled());
        System.out.println("PASS tooltip, read-only and disabled state");

        List<Node> lists = scene.get(root + "Lists");
        ComboBox<?> combo = unique(lists, ComboBox.class, control -> control.getItems().size() > 3);
        ListView<?> list = unique(lists, ListView.class, control -> true);
        expect(40, combo.getItems().size());
        expect(combo.getItems(), list.getItems());
        list.getSelectionModel().select(39);
        expect(combo.getItems().get(39), list.getSelectionModel().getSelectedItem());
        TableView<?> table = unique(lists, TableView.class, control -> true);
        expect(40, table.getItems().size());
        expect(Arrays.asList("ID", "Name", "Category", "Quantity", "Available"), headers(table));
        int cellsRead = 0;
        for (int row = 0; row < table.getItems().size(); row++) {
            for (TableColumn<?, ?> column : table.getVisibleLeafColumns()) {
                Objects.requireNonNull(column.getCellData(row));
                cellsRead++;
            }
        }
        expect(200, cellsRead);
        expect("Inventory item 40", table.getVisibleLeafColumn(1).getCellData(39));
        unique(lists, CheckBox.class, control -> control.getText().equals("Hide Available column")).setSelected(true);
        expect(Arrays.asList("ID", "Name", "Category", "Quantity"), headers(table));
        System.out.println("PASS 40 combo options, 40 list items and live selection, 200 cells and hidden column");

        expect("Profiles", textField(scene.get(root + "Advanced / Profiles"), "Mode").getText());
        List<Node> defaults = scene.get(root + "Advanced / Defaults");
        expect("Defaults", textField(defaults, "Mode").getText());
        TreeView<?> tree = unique(defaults, TreeView.class, control -> true);
        List<String> paths = new ArrayList<>();
        treePaths(tree.getRoot(), "", paths);
        expect(Arrays.asList("Node A", "Node A / Computer 01", "Node A / Computer 01 / Inventory App",
                "Node A / Computer 02", "Node A / Computer 02 / Inventory App"), paths);
        System.out.println("PASS inactive nested tabs and distinct paths for same-named tree leaves");

        List<Node> temperature = scene.get(root + "Temperature");
        ProgressBar gauge = unique(temperature, ProgressBar.class, control -> true);
        Slider slider = unique(temperature, Slider.class, control -> true);
        expect(0.625, gauge.getProgress());
        slider.setValue(30);
        expect(0.75, gauge.getProgress());
        System.out.println("PASS unregistered heading and gauge discovered; gauge updated from 0.625 to 0.75");
    }

    private static void visit(Node node, String scope, Map<String, List<Node>> scene) {
        // Traverse application content instead of implementation nodes created by control skins.
        if (node instanceof Control) scene.computeIfAbsent(scope, key -> new ArrayList<>()).add(node);
        if (node instanceof TabPane) {
            for (Tab tab : ((TabPane) node).getTabs()) visit(tab.getContent(), scope + " / " + tab.getText(), scene);
        } else if (node instanceof SplitPane) {
            for (Node child : ((SplitPane) node).getItems()) visit(child, scope, scene);
        } else if (node instanceof TitledPane) {
            visit(((TitledPane) node).getContent(), scope, scene);
        } else if (node instanceof ScrollPane) {
            visit(((ScrollPane) node).getContent(), scope, scene);
        } else if (node instanceof Parent && !(node instanceof Control)) {
            for (Node child : ((Parent) node).getChildrenUnmodifiable()) visit(child, scope, scene);
        }
    }

    private static TextField textField(List<Node> nodes, String caption) {
        return TextField.class.cast(unique(nodes, Label.class,
                label -> label.getText().equals(caption) && label.getLabelFor() instanceof TextField).getLabelFor());
    }

    private static <T extends Node> T unique(List<Node> nodes, Class<T> type, Predicate<T> match) {
        T result = null;
        for (Node node : Objects.requireNonNull(nodes, "Missing scene scope")) {
            if (!type.isInstance(node) || !match.test(type.cast(node))) continue;
            if (result != null) throw new AssertionError("Ambiguous match: " + type.getSimpleName());
            result = type.cast(node);
        }
        return Objects.requireNonNull(result, type.getSimpleName());
    }

    private static List<String> headers(TableView<?> table) {
        List<String> result = new ArrayList<>();
        table.getVisibleLeafColumns().forEach(column -> result.add(column.getText()));
        return result;
    }

    private static void treePaths(TreeItem<?> item, String parent, List<String> paths) {
        String path = parent.isEmpty() ? item.getValue().toString() : parent + " / " + item.getValue();
        paths.add(path);
        for (TreeItem<?> child : item.getChildren()) treePaths(child, path, paths);
    }

    private static void expect(Object expected, Object actual) {
        if (!Objects.equals(expected, actual)) throw new AssertionError("Expected " + expected + ", got " + actual);
    }
}
