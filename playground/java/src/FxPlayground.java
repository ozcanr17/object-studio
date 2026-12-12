import javafx.application.Application;
import javafx.collections.FXCollections;
import javafx.geometry.Insets;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.ComboBox;
import javafx.scene.control.Label;
import javafx.scene.control.Tab;
import javafx.scene.control.TabPane;
import javafx.scene.control.TextField;
import javafx.scene.control.Tooltip;
import javafx.scene.layout.GridPane;
import javafx.scene.layout.VBox;
import javafx.stage.Stage;

public class FxPlayground extends Application {
    @Override
    public void start(Stage stage) {
        TextField number = new TextField("12");
        number.setId("numeric-value");
        number.setTooltip(new Tooltip("Enter 1 to 9 digits (0 to 9)."));
        number.setAccessibleHelp("os-tooltip:" + number.getTooltip().getText());
        Label caption = new Label("Numeric Value");
        caption.setLabelFor(number);
        ComboBox<String> choices = new ComboBox<>(FXCollections.observableArrayList("Standard", "Extended"));
        choices.getSelectionModel().selectFirst();
        Label result = new Label("Ready");
        Button apply = new Button("Apply");
        apply.setOnAction(event -> result.setText(number.getText().matches("[0-9]{1,9}")
                ? "Applied: " + number.getText() : "Enter 1 to 9 digits"));
        GridPane form = new GridPane();
        Label choiceCaption = new Label("Inventory Option");
        choiceCaption.setLabelFor(choices);
        form.setHgap(8);
        form.setVgap(8);
        form.addRow(0, caption, number);
        form.addRow(1, choiceCaption, choices);
        form.add(apply, 1, 2);
        form.add(result, 1, 3);
        form.setAccessibleHelp("os-tab-scope:Validation");
        form.setPadding(new Insets(16));
        VBox advanced = new VBox(new TabPane(mode("Profiles"), mode("Defaults")));
        advanced.setAccessibleHelp("os-tab-scope:Advanced");
        stage.setTitle("Settings Window \u00b7 JavaFX");
        stage.setScene(new Scene(new TabPane(tab("Validation", form),
                tab("Advanced", advanced)), 420, 245));
        stage.show();
    }

    private static Tab mode(String title) {
        TextField field = new TextField(title);
        Label label = new Label("Mode");
        label.setLabelFor(field);
        GridPane pane = new GridPane();
        pane.setHgap(8);
        pane.addRow(0, label, field);
        pane.setAccessibleHelp("os-tab-scope:Advanced \u203a " + title);
        pane.setPadding(new Insets(16));
        return tab(title, pane);
    }

    private static Tab tab(String title, javafx.scene.Node content) {
        Tab tab = new Tab(title, content);
        tab.setClosable(false);
        return tab;
    }

    public static void main(String[] arguments) {
        launch(FxPlayground.class, arguments);
    }
}
