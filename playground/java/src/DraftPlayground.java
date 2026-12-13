import java.util.*;
import javafx.application.Platform;
import javafx.beans.property.SimpleStringProperty;
import javafx.geometry.Insets;
import javafx.scene.Node;
import javafx.scene.Scene;
import javafx.scene.canvas.Canvas;
import javafx.scene.control.*;
import javafx.scene.image.ImageView;
import javafx.scene.image.WritableImage;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;

/** Optional test gallery. The normal inventory JAR is loaded unchanged. */
public class DraftPlayground extends FxPlayground {
    private static final String PAGE = "Coverage";

    private <T extends Control> T sample(String role, T control) {
        controls.add(new Entry(PAGE, role, "Sample " + role, control));
        return control;
    }

    private static Label graphic(Node node) {
        Label view = new Label(null, node);
        view.setPadding(Insets.EMPTY);
        view.setMaxSize(Region.USE_PREF_SIZE, Region.USE_PREF_SIZE);
        return view;
    }

    private static class Swatch extends Label {
        Swatch() {
            setStyle("-fx-background-color: #468bd7;");
            setPrefSize(44, 28);
        }
    }

    @Override Scene createScene() {
        Scene scene = super.createScene();
        StackPane root = (StackPane) scene.getRoot();
        TabPane tabs = (TabPane) ((BorderPane) root.getChildren().get(0)).getCenter();
        GridPane grid = new GridPane();
        grid.setHgap(14);
        grid.setVgap(14);
        grid.setPadding(new Insets(16));
        Tab tab = new Tab(PAGE, grid);
        tab.setClosable(false);
        tabs.getTabs().add(tab);

        Label item = sample("menuitem", new Label("Help"));
        MenuButton menu = sample("menu", new MenuButton("File", null, new CustomMenuItem(item)));
        SplitMenuButton split = sample("split_button", new SplitMenuButton(new MenuItem("Preview")));
        split.setText("Options");
        TextArea notes = new TextArea("One\nTwo");
        notes.setPrefSize(215, 100);
        controls.add(new Entry(PAGE, "textarea", "Notes", notes));
        TextArea document = sample("document", new TextArea("Inventory reference document"));
        document.setEditable(false);
        document.setPrefSize(215, 100);

        TableView<String> table = new TableView<>();
        table.setPrefSize(220, 105);
        TableColumn<String, String> column = new TableColumn<>();
        column.setGraphic(sample("header", new Label("Item")));
        column.setCellValueFactory(row -> new SimpleStringProperty(row.getValue()));
        table.getColumns().add(column);
        table.getItems().add("Notebook");
        ListView<String> list = new ListView<>();
        list.setPrefSize(215, 95);
        list.getItems().add("Paper");
        TreeView<String> tree = new TreeView<>(new TreeItem<>("Office"));
        tree.setPrefSize(215, 95);
        grid.addRow(0, notes, document, table);
        grid.addRow(1, list, tree, split);
        grid.addRow(2, sample("link", new Hyperlink("Index")),
                    sample("hyperlink", new Hyperlink("Contents")), sample("custom", new Swatch()));
        WritableImage image = new WritableImage(32, 32);
        for (int y = 0; y < 32; ++y)
            for (int x = 0; x < 32; ++x) image.getPixelWriter().setColor(x, y, Color.TEAL);
        Canvas canvas = new Canvas(120, 55);
        canvas.getGraphicsContext2D().setFill(Color.ORANGE);
        canvas.getGraphicsContext2D().fillOval(5, 5, 45, 45);
        Label drawing = graphic(canvas);
        controls.add(new Entry(PAGE, "canvas", "Preview drawing", drawing));
        grid.addRow(3, sample("image", graphic(new ImageView(image))), drawing, menu);
        tab.setOnSelectionChanged(event -> {
            if (!tab.isSelected()) {
                menu.hide();
                return;
            }
            Platform.runLater(() -> {
                root.applyCss();
                root.layout();
                controls.removeIf(entry -> PAGE.equals(entry.tab) &&
                    Arrays.asList("cell", "listitem", "treeitem").contains(entry.role));
                visibleCell(table, ".table-cell", "cell");
                visibleCell(list, ".list-cell", "listitem");
                visibleCell(tree, ".tree-cell", "treeitem");
                menu.show();
            });
        });
        return scene;
    }

    private void visibleCell(Control parent, String selector, String role) {
        for (Node node : parent.lookupAll(selector)) {
            if (node instanceof IndexedCell && node.isVisible()) {
                IndexedCell<?> cell = (IndexedCell<?>) node;
                if (!cell.isEmpty() && cell.getIndex() == 0) sample(role, cell);
            }
        }
    }

    public static void main(String[] args) {
        launch(DraftPlayground.class, args);
    }
}
