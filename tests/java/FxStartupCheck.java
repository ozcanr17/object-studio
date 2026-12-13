import java.util.List;
import java.util.stream.Collectors;

import javafx.application.Platform;
import javafx.application.Preloader;
import javafx.beans.InvalidationListener;
import javafx.beans.Observable;
import javafx.scene.Node;
import javafx.scene.control.*;
import javafx.stage.Stage;
import javafx.stage.Window;

/** Test-only startup check for the stock inventory lab JAR. No model or action files. */
public final class FxStartupCheck extends Preloader {
    @Override public void start(Stage unused) {}

    @Override public void handleStateChangeNotification(StateChangeNotification change) {
        if (change.getType() != StateChangeNotification.Type.BEFORE_START ||
                change.getApplication() == null || change.getApplication().getClass() != FxPlayground.class) return;
        // BEFORE_START can arrive before Application.start is even on the FX queue.
        Window.getWindows().addListener(new InvalidationListener() {
            @Override public void invalidated(Observable source) {
                if (!Window.getWindows().isEmpty()) {
                    Window.getWindows().removeListener(this);
                    Platform.runLater(FxStartupCheck::verifyWindow);
                }
            }
        });
    }

    private static void verifyWindow() {
        try {
            require(System.getenv("OBJECT_STUDIO_FIXTURE_DATA") == null &&
                    System.getenv("OBJECT_STUDIO_FIXTURE_ACTION") == null, "Private channel configured");
            List<Window> windows = Window.getWindows();
            require(windows.size() == 1 && windows.get(0) instanceof Stage
                    && "Settings Window \u00b7 JavaFX".equals(((Stage) windows.get(0)).getTitle()),
                    "Expected exactly one inventory lab stage");
            inspect(windows.get(0).getScene().getRoot());
            System.out.println("PASS FxStartupCheck");
            Platform.exit();
        } catch (RuntimeException | AssertionError failure) {
            failure.printStackTrace();
            System.exit(1);
        }
    }

    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }

    private static Node page(Node parent, String title) {
        List<Tab> tabs = parent.lookupAll(".tab-pane").stream().filter(TabPane.class::isInstance)
                .flatMap(n -> ((TabPane) n).getTabs().stream()).filter(t -> title.equals(t.getText()))
                .collect(Collectors.toList());
        require(tabs.size() == 1, "Missing or ambiguous tab: " + title);
        return tabs.get(0).getContent();
    }

    private static String field(Node page, String caption) {
        List<Node> labels = page.lookupAll(".label").stream().filter(Label.class::isInstance)
                .filter(n -> caption.equals(((Label) n).getText())).collect(Collectors.toList());
        require(labels.size() == 1, "Missing or ambiguous label: " + caption);
        Node input = ((Label) labels.get(0)).getLabelFor();
        require(input instanceof TextField, "No associated textbox: " + caption);
        return ((TextField) input).getText();
    }

    private static void inspect(Node root) {
        System.out.printf("Java %s / JavaFX %s%n", System.getProperty("java.version"),
                System.getProperty("javafx.runtime.version"));
        Node general = page(root, "General");
        String name = field(general, "Name");
        CheckBox enabled = (CheckBox) general.lookup(".check-box");
        Slider scale = (Slider) general.lookup(".slider");
        System.out.printf("Name=%s Enabled=%s Scale=%s%n", name, enabled.isSelected(), scale.getValue());
        require("Sample".equals(name) && "Enabled".equals(enabled.getText()) &&
                enabled.isSelected() && scale.getValue() == 100, "Unexpected initial controls");

        // Tab contents are already constructed by this fixture. Do not select a tab.
        Node lists = page(root, "Lists");
        // ComboBox skins have their own ListViews. Only use the lab's split-pane items.
        SplitPane data = (SplitPane) lists.lookup(".split-pane");
        require(data.getItems().size() == 2 && data.getItems().get(0) instanceof TableView &&
                data.getItems().get(1) instanceof ListView, "Unexpected inventory layout");
        TableView<?> table = (TableView<?>) data.getItems().get(0);
        ListView<?> list = (ListView<?>) data.getItems().get(1);
        List<Integer> optionCounts = lists.lookupAll(".combo-box").stream().filter(ComboBox.class::isInstance)
                .map(n -> ((ComboBox<?>) n).getItems().size()).sorted().collect(Collectors.toList());
        System.out.println("Combo option counts=" + optionCounts);
        require(optionCounts.equals(List.of(3, 40)), "Unexpected choices");
        Object quantity = table.getColumns().get(3).getCellData(2);
        System.out.printf("List=%d Table=%dx%d Quantity[2]=%s%n", list.getItems().size(),
                table.getItems().size(), table.getColumns().size(), quantity);
        require(list.getItems().size() == 40 && table.getItems().size() == 40 &&
                table.getColumns().size() == 5 && "15".equals(quantity), "Unexpected collection contents");
        Node advanced = page(root, "Advanced");
        String profiles = field(page(advanced, "Profiles"), "Mode");
        String defaults = field(page(advanced, "Defaults"), "Mode");
        System.out.printf("Profiles/Mode=%s Defaults/Mode=%s%n", profiles, defaults);
        require("Profiles".equals(profiles) && "Defaults".equals(defaults), "Mixed tab scopes");
    }
}
