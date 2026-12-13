import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javafx.animation.*;
import javafx.application.Application;
import javafx.beans.property.SimpleStringProperty;
import javafx.collections.FXCollections;
import javafx.collections.transformation.FilteredList;
import javafx.geometry.Insets;
import javafx.geometry.Bounds;
import javafx.scene.Node;
import javafx.scene.Parent;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.control.cell.TextFieldTableCell;
import javafx.scene.input.*;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;
import javafx.scene.shape.Rectangle;
import javafx.stage.Stage;
import javafx.util.Duration;

public class FxPlayground extends Application {
    private static final String TITLE = "Settings Window \u00b7 JavaFX";
    private static final String VERSION = "1.0.0";
    private static final int NUMBER_MIN = 10;
    private static final int NUMBER_MAX = 100;
    private final TabPane tabs = new TabPane();
    private final TabPane nested = new TabPane();
    final List<Entry> controls = new ArrayList<>();
    private TextField draft;
    private TextField status;
    private TextField number;
    private Label validationStatus;
    private String appliedNumber = "12";
    private String applied;
    private boolean saving;
    private Timeline polling;
    private Stage stage;
    private Pane overlay;
    private Rectangle outline;
    private PauseTransition outlineTimer;
    private Path model;
    private Path actions;

    @Override
    public void start(Stage stage) {
        this.stage = stage;
        Scene scene = createScene();
        stage.setTitle(TITLE);
        stage.setScene(scene);
        stage.show();

        String modelPath = System.getenv("OBJECT_STUDIO_FIXTURE_DATA");
        String actionPath = System.getenv("OBJECT_STUDIO_FIXTURE_ACTION");
        if (modelPath != null && actionPath != null) {
            model = Paths.get(modelPath);
            actions = Paths.get(actionPath);
            publish();
            polling = new Timeline(new KeyFrame(Duration.millis(120), event -> {
                handleRequest();
                publish();
            }));
            polling.setCycleCount(Animation.INDEFINITE);
            polling.play();
        }
    }

    Scene createScene() {
        tabs.getTabs().addAll(tab("General", general()), tab("Lists", lists()),
                tab("Validation", validation()), tab("Advanced", advanced()), tab("Temperature", temperature()));
        Label heading = new Label("Studio Inventory Lab");
        heading.getStyleClass().add("heading");
        Label detail = new Label("Synthetic catalog  /  Settings");
        VBox header = new VBox(4, heading, detail);
        header.getStyleClass().add("header");
        BorderPane layout = new BorderPane(tabs, header, null, null, null);
        overlay = new Pane();
        overlay.setMouseTransparent(true);
        outline = new Rectangle();
        outline.setManaged(false);
        outline.setFill(Color.TRANSPARENT);
        outline.setStroke(Color.web("#ffdb39"));
        outline.setStrokeWidth(3);
        outline.setVisible(false);
        overlay.getChildren().add(outline);
        outlineTimer = new PauseTransition();
        outlineTimer.setOnFinished(event -> outline.setVisible(false));
        tabs.getSelectionModel().selectedItemProperty().addListener((observable, previous, selected) -> outline.setVisible(false));
        nested.getSelectionModel().selectedItemProperty().addListener((observable, previous, selected) -> outline.setVisible(false));
        Scene scene = new Scene(new StackPane(layout, overlay), 870, 620);
        java.net.URL style = getClass().getResource("/inventory.css");
        if (style != null) scene.getStylesheets().add(style.toExternalForm());
        return scene;
    }

    private Node general() {
        String tab = "General";
        GridPane form = form();
        draft = add(tab, "textbox", "Name", new TextField("Sample"));
        form.addRow(0, caption("Name", draft), draft);
        TextArea description = add(tab, "textbox", "Description", new TextArea("Sample catalog notes"));
        description.setPrefRowCount(2);
        form.addRow(1, caption("Description", description), description);
        CheckBox enabled = add(tab, "checkbox", "Enabled", new CheckBox("Enabled"));
        enabled.setSelected(true);
        ToggleGroup group = new ToggleGroup();
        RadioButton standard = add(tab, "radio", "Standard", new RadioButton("Standard"));
        RadioButton extended = add(tab, "radio", "Extended", new RadioButton("Extended"));
        standard.setToggleGroup(group);
        extended.setToggleGroup(group);
        standard.setSelected(true);
        ToggleButton toggle = add(tab, "toggle", "Live preview", new ToggleButton("Live preview"));
        toggle.setMinWidth(92);
        toggle.selectedProperty().addListener((observable, oldState, newState) -> paintSwitch(toggle));
        paintSwitch(toggle);
        form.addRow(2, new Label("Display"), new HBox(14, enabled, standard, extended, toggle));
        Slider slider = add(tab, "slider", "Preview scale", new Slider(50, 150, 100));
        slider.setShowTickLabels(true);
        slider.setBlockIncrement(5);
        form.addRow(3, caption("Preview scale", slider), slider);
        Spinner<Integer> spinner = add(tab, "spinbox", "Font Size", new Spinner<>(8, 36, 12));
        spinner.setEditable(true);
        form.addRow(4, caption("Font Size", spinner), spinner);
        DatePicker date = add(tab, "date", "Review Date", new DatePicker(java.time.LocalDate.of(2026, 12, 12)));
        form.addRow(5, caption("Review Date", date), date);
        status = add(tab, "textbox", "Status", new TextField("Ready"));
        status.setEditable(false);
        form.addRow(6, caption("Status", status), status);
        Button apply = add(tab, "button", "Apply", new Button("Apply"));
        apply.getStyleClass().add("accent");
        apply.setOnAction(event -> {
            String candidate = draft.getText();
            saving = true;
            apply.setDisable(true);
            status.setText("Applying...");
            PauseTransition delay = new PauseTransition(Duration.millis(400));
            delay.setOnFinished(finished -> {
                applied = candidate;
                saving = false;
                apply.setDisable(false);
                status.setText("Applied: " + applied);
            });
            delay.play();
        });
        Button reset = add(tab, "button", "Reset", new Button("Reset draft"));
        reset.setOnAction(event -> draft.setText(applied == null ? "Sample" : applied));
        form.add(new HBox(8, apply, reset), 1, 7);
        return form;
    }

    private Node lists() {
        String tab = "Lists";
        ComboBox<String> category = add(tab, "combobox", "Category",
                new ComboBox<>(FXCollections.observableArrayList("Books", "Tools", "Supplies")));
        category.getSelectionModel().selectFirst();
        List<String> names = new ArrayList<>();
        for (int i = 1; i <= 40; i++) names.add(String.format("Item %02d \u00b7 Sample inventory option", i));
        ComboBox<String> option = add(tab, "combobox", "Inventory Option",
                new ComboBox<>(FXCollections.observableArrayList(names)));
        option.setVisibleRowCount(8);
        option.getSelectionModel().selectFirst();
        ListView<String> list = add(tab, "list", "Inventory List", new ListView<>(FXCollections.observableArrayList(names)));
        list.getSelectionModel().selectFirst();
        list.setPrefWidth(285);
        TextField selection = add(tab, "textbox", "Inventory Selection", new TextField(names.get(0)));
        selection.setEditable(false);
        list.getSelectionModel().selectedItemProperty().addListener((obs, previous, current) ->
                selection.setText(current == null ? "" : current));
        list.setOnKeyPressed(event -> {
            String selected = list.getSelectionModel().getSelectedItem();
            if (event.isShortcutDown() && event.getCode() == KeyCode.C && selected != null) {
                ClipboardContent content = new ClipboardContent();
                content.putString(selected);
                Clipboard.getSystemClipboard().setContent(content);
                event.consume();
            }
        });
        TableView<List<String>> table = add(tab, "table", "Inventory Table", new TableView<>());
        table.setEditable(true);
        String[] headers = {"ID", "Name", "Category", "Quantity", "Available"};
        for (int i = 0; i < headers.length; i++) {
            final int index = i;
            TableColumn<List<String>, String> column = new TableColumn<>(headers[i]);
            column.setCellValueFactory(row -> new SimpleStringProperty(row.getValue().get(index)));
            column.setEditable(i == 1);
            if (i == 1) {
                column.setCellFactory(TextFieldTableCell.forTableColumn());
                column.setOnEditCommit(event -> event.getRowValue().set(index, event.getNewValue()));
            }
            table.getColumns().add(column);
        }
        for (int i = 1; i <= names.size(); i++) {
            table.getItems().add(Arrays.asList(Integer.toString(i), "Inventory item " + i,
                    category.getItems().get(i % 3), Integer.toString(i * 5), i % 2 == 0 ? "Yes" : "No"));
        }
        table.setColumnResizePolicy(TableView.CONSTRAINED_RESIZE_POLICY);
        TextField search = add(tab, "textbox", "Search Inventory", new TextField());
        search.setPromptText("Find inventory item");
        FilteredList<List<String>> filtered = new FilteredList<>(table.getItems());
        table.setItems(filtered);
        search.textProperty().addListener((obs, previous, query) -> filtered.setPredicate(row ->
                row.get(1).toLowerCase(Locale.ROOT).contains(query.toLowerCase(Locale.ROOT))));
        CheckBox hide = add(tab, "checkbox", "Hide Available column", new CheckBox("Hide Available column"));
        table.getColumns().get(4).visibleProperty().bind(hide.selectedProperty().not());
        SplitPane data = new SplitPane(table, list);
        data.setDividerPositions(0.70);
        VBox.setVgrow(data, Priority.ALWAYS);
        HBox filters = new HBox(10, caption("Category", category), category,
                caption("Inventory Option", option), option);
        VBox view = new VBox(10, filters, new HBox(10, search, hide), data, selection);
        view.setPadding(new Insets(14));
        return view;
    }

    private Node validation() {
        GridPane form = form();
        number = add("Validation", "textbox", "Numeric Value", new TextField("12"));
        Label label = caption("Numeric Value", number);
        label.setTooltip(new Tooltip("Number chosen for this validation sample."));
        number.setTooltip(new Tooltip("Enter 1 to 9 digits (0 to 9). Accepted range: 10–100."));
        number.setAccessibleHelp("os-tooltip:" + number.getTooltip().getText());
        form.addRow(0, label, number);
        TextField readOnly = add("Validation", "textbox", "Reference", new TextField("Read-only example"));
        readOnly.setEditable(false);
        form.addRow(1, caption("Reference", readOnly), readOnly);
        TextField disabled = add("Validation", "textbox", "Disabled Field", new TextField("Unavailable for edits"));
        disabled.setDisable(true);
        form.addRow(2, caption("Disabled Field", disabled), disabled);
        validationStatus = add("Validation", "label", "Validation Status", new Label());
        Button apply = add("Validation", "button", "Apply", new Button("Apply"));
        apply.setOnAction(event -> {
            if (validNumber()) appliedNumber = number.getText();
            paintNumber();
        });
        number.textProperty().addListener((observable, before, after) -> paintNumber());
        form.addRow(3, validationStatus, apply);
        paintNumber();
        return form;
    }

    private static void paintSwitch(ToggleButton toggle) {
        boolean active = toggle.isSelected();
        String background = active ? "#16734e" : "#515964";
        String foreground = active ? "#ffffff" : "#d1d7dd";
        toggle.setText(active ? "Active" : "Inactive");
        toggle.setStyle("-fx-background-color:" + background + "; -fx-text-fill:" + foreground + ";");
        toggle.getProperties().put("background", background);
        toggle.getProperties().put("foreground", foreground);
    }

    private boolean validNumber() {
        String value = number.getText();
        if (!value.matches("[0-9]{1,9}")) return false;
        int parsed = Integer.parseInt(value);
        return NUMBER_MIN <= parsed && parsed <= NUMBER_MAX;
    }

    private void paintNumber() {
        boolean valid = validNumber();
        boolean saved = valid && number.getText().equals(appliedNumber);
        String foreground = !valid ? "#fc5a4e" : saved ? "#ffffff" : "#72d6a7";
        String border = !valid ? "#fc5a4e" : saved ? "#52616e" : "#72d6a7";
        number.setStyle("-fx-text-fill:" + foreground + "; -fx-border-color:" + border + "; -fx-border-width:2;");
        number.getProperties().put("foreground", foreground);
        number.getProperties().put("border", border);
        number.getProperties().put("validation_state", !valid ? "invalid" : saved ? "applied" : "valid");
        validationStatus.setText(!valid ? "Invalid · enter 10–100" :
                saved ? "Applied: " + appliedNumber : "Valid · awaiting Apply");
    }

    private Node advanced() {
        for (String page : Arrays.asList("Profiles", "Defaults")) {
            TextField field = add("Advanced \u203a " + page, "textbox", "Mode", new TextField(page));
            GridPane form = form();
            form.addRow(0, caption("Mode", field), field);
            if ("Defaults".equals(page)) {
                TreeItem<String> root = new TreeItem<>("Node A");
                for (String computer : Arrays.asList("Computer 01", "Computer 02")) {
                    TreeItem<String> branch = new TreeItem<>(computer);
                    branch.getChildren().add(new TreeItem<>("Inventory App"));
                    root.getChildren().add(branch);
                }
                TreeView<String> tree = add("Advanced › Defaults", "tree", "Deployment Tree", new TreeView<>(root));
                tree.setPrefHeight(210);
                String groupName = "Deployment Controls";
                TitledPane group = add("Advanced › Defaults", "group", groupName, new TitledPane(groupName, tree));
                group.setCollapsible(false);
                group.getProperties().put("fixture_panel", groupName);
                tree.getProperties().put("fixture_panel", groupName);
                form.add(group, 0, 1, 2, 1);
                form.add(new Label("Deployment inventory"), 0, 2, 2, 1);
            }
            nested.getTabs().add(tab(page, form));
        }
        return nested;
    }

    private Node temperature() {
        String tab = "Temperature";
        Label value = add(tab, "label", "Temperature", new Label());
        value.getStyleClass().add("measurement");
        ComboBox<String> units = add(tab, "combobox", "Temperature Unit",
                new ComboBox<>(FXCollections.observableArrayList("°C", "°F", "K")));
        units.getStyleClass().add("measurement-unit");
        units.getSelectionModel().selectFirst();
        units.setTooltip(new Tooltip("Change the unit for the temperature to the left."));
        value.getProperties().put("unit_selector", "Temperature Unit");
        units.getProperties().put("unit_for", "Temperature");

        Slider input = add(tab, "slider", "Simulated temperature", new Slider(-30, 50, 20));
        input.setShowTickLabels(true);
        input.setMajorTickUnit(20);
        ProgressBar gauge = new ProgressBar();
        gauge.setAccessibleText("Temperature progress");
        gauge.setMaxWidth(Double.MAX_VALUE);
        Runnable update = () -> {
            String unit = units.getValue();
            double celsius = input.getValue();
            double reading = "°F".equals(unit) ? celsius * 9 / 5 + 32 : "K".equals(unit) ? celsius + 273.15 : celsius;
            value.setText(String.format(Locale.ROOT, "%.2f", reading));
            value.getProperties().put("measurement_unit", unit);
            gauge.setProgress((celsius - input.getMin()) / (input.getMax() - input.getMin()));
        };
        units.valueProperty().addListener((observable, previous, current) -> update.run());
        input.valueProperty().addListener((observable, previous, current) -> update.run());
        update.run();

        HBox reading = new HBox(10, new Label("Temperature"), value, units);
        reading.setAlignment(javafx.geometry.Pos.CENTER_LEFT);
        VBox view = new VBox(14, reading, gauge, caption("Simulated temperature", input), input);
        view.setPadding(new Insets(20));
        view.setMaxWidth(510);
        return view;
    }

    private static GridPane form() {
        GridPane form = new GridPane();
        form.setHgap(12);
        form.setVgap(10);
        form.setPadding(new Insets(18));
        return form;
    }

    private static Label caption(String text, Node field) {
        Label caption = new Label(text);
        caption.setLabelFor(field);
        field.getProperties().put("caption", caption);
        return caption;
    }

    private <T extends Control> T add(String tab, String role, String label, T control) {
        controls.add(new Entry(tab, role, label, control));
        if (!(control instanceof TextInputControl)) control.setAccessibleText(label);
        return control;
    }

    private static Tab tab(String title, Node content) {
        content.setAccessibleHelp("os-tab-scope:" + title);
        Tab tab = new Tab(title, content);
        tab.getStyleClass().add("fixture-tab-" + title.toLowerCase(Locale.ROOT));
        tab.setClosable(false);
        return tab;
    }

    String currentTab() {
        String tab = tabs.getSelectionModel().getSelectedItem().getText();
        return "Advanced".equals(tab) ? tab + " \u203a " + nested.getSelectionModel().getSelectedItem().getText() : tab;
    }

    private static boolean selectTab(TabPane pane, String name) {
        for (Tab tab : pane.getTabs()) {
            if (tab.getText().equals(name)) {
                pane.getSelectionModel().select(tab);
                return true;
            }
        }
        return false;
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> state(Entry entry) {
        Control node = entry.control;
        Map<String, Object> data = new LinkedHashMap<>();
        boolean visible = (entry.tab.isEmpty() || entry.tab.equals(currentTab())) && node.isVisible();
        data.put("visible", visible);
        if (visible) {
            Bounds bounds = node.localToScreen(node.getBoundsInLocal());
            if (bounds != null && bounds.getWidth() > 0 && bounds.getHeight() > 0) {
                data.put("bounds", Arrays.asList(bounds.getMinX(), bounds.getMinY(), bounds.getWidth(), bounds.getHeight()));
            }
        }
        data.put("enabled", !node.isDisabled());
        if (node.getTooltip() != null) data.put("tooltip", node.getTooltip().getText());
        Label label = (Label) node.getProperties().get("caption");
        if (label != null) {
            data.put("caption", label.getText());
            if (label.getTooltip() != null) data.put("caption_tooltip", label.getTooltip().getText());
        }
        if (node instanceof TextInputControl) {
            TextInputControl field = (TextInputControl) node;
            data.put("value", field.getText());
            data.put("read_only", !field.isEditable());
        }
        if (node instanceof Label) data.put("value", ((Label) node).getText());
        if (node == number) {
            data.put("minimum", NUMBER_MIN);
            data.put("maximum", NUMBER_MAX);
            data.put("applied_value", appliedNumber);
            data.put("apply_confirmation", number.getText().equals(appliedNumber) ? "confirmed" : "pending");
        }
        for (String field : Arrays.asList("foreground", "background", "border", "validation_state",
                "measurement_unit", "unit_selector", "unit_for")) {
            if (node.getProperties().containsKey(field)) data.put(field, node.getProperties().get(field));
        }
        if (node == draft) {
            if (applied != null) data.put("applied_value", applied);
            data.put("apply_confirmation", saving ? "pending" : applied == null ? "unconfirmed" :
                    applied.equals(draft.getText()) ? "confirmed" : "pending");
        }
        if (node instanceof CheckBox) data.put("selected", ((CheckBox) node).isSelected());
        if (node instanceof ToggleButton) data.put("selected", ((ToggleButton) node).isSelected());
        if ("toggle".equals(entry.role)) data.put("display_text", ((ToggleButton) node).getText());
        if (node instanceof Slider) {
            Slider slider = (Slider) node;
            data.put("value", slider.getValue());
            data.put("minimum", (int) slider.getMin());
            data.put("maximum", (int) slider.getMax());
        }
        if (node instanceof Spinner) {
            Spinner<?> spinner = (Spinner<?>) node;
            if (spinner.getValue() != null) data.put("value", spinner.getValue());
            if (spinner.getValueFactory() instanceof SpinnerValueFactory.IntegerSpinnerValueFactory) {
                SpinnerValueFactory.IntegerSpinnerValueFactory range =
                        (SpinnerValueFactory.IntegerSpinnerValueFactory) spinner.getValueFactory();
                data.put("minimum", range.getMin());
                data.put("maximum", range.getMax());
            }
        }
        if (node instanceof ProgressIndicator && !((ProgressIndicator) node).isIndeterminate())
            data.put("value", ((ProgressIndicator) node).getProgress());
        if (node instanceof DatePicker && ((DatePicker) node).getValue() != null) {
            data.put("value", ((DatePicker) node).getValue().toString());
        }
        if (node instanceof ComboBox) {
            ComboBox<String> box = (ComboBox<String>) node;
            options(data, box.getItems(), box.getSelectionModel().getSelectedItem());
            if (box.getItems().size() > box.getVisibleRowCount()) data.put("control_variant", "comboboxlist");
        }
        if (node instanceof ListView) {
            ListView<String> list = (ListView<String>) node;
            options(data, list.getItems(), list.getSelectionModel().getSelectedItem());
        }
        if (node instanceof TableView) {
            TableView<List<String>> table = (TableView<List<String>>) node;
            List<String> headers = new ArrayList<>();
            List<TableColumn<List<String>, ?>> columns = table.getVisibleLeafColumns();
            columns.forEach(column -> headers.add(column.getText()));
            List<Map<String, Object>> cells = new ArrayList<>();
            for (int row = 0; row < table.getItems().size(); row++) {
                for (int col = 0; col < headers.size(); col++) {
                    Map<String, Object> cell = new LinkedHashMap<>();
                    cell.put("row", row);
                    cell.put("column", col);
                    cell.put("label", columns.get(col).getCellData(row));
                    cells.add(cell);
                }
            }
            data.put("rows", table.getItems().size());
            data.put("columns", headers.size());
            data.put("headers", headers);
            data.put("cells", cells);
            data.put("table_visible", true);
        }
        if (node instanceof TreeView) {
            TreeView<String> tree = (TreeView<String>) node;
            Map<String, TreeItem<String>> entries = new LinkedHashMap<>();
            treeEntries(tree.getRoot(), "", entries);
            List<String> expanded = new ArrayList<>();
            String selected = null;
            for (Map.Entry<String, TreeItem<String>> item : entries.entrySet()) {
                if (item.getValue().isExpanded()) expanded.add(item.getKey());
                if (item.getValue() == tree.getSelectionModel().getSelectedItem()) selected = item.getKey();
            }
            options(data, new ArrayList<>(entries.keySet()), selected);
            data.put("expanded", expanded);
        }
        return data;
    }

    static void sceneControls(Node node, String scope, Map<String, List<Control>> scene) {
        if (node instanceof Control) scene.computeIfAbsent(scope, path -> new ArrayList<>()).add((Control) node);
        if (node instanceof TabPane) {
            for (Tab tab : ((TabPane) node).getTabs())
                sceneControls(tab.getContent(), scope.isEmpty() ? tab.getText() : scope + " › " + tab.getText(), scene);
        } else if (node instanceof SplitPane) {
            for (Node child : ((SplitPane) node).getItems()) sceneControls(child, scope, scene);
        } else if (node instanceof TitledPane) {
            sceneControls(((TitledPane) node).getContent(), scope, scene);
        } else if (node instanceof ScrollPane) {
            sceneControls(((ScrollPane) node).getContent(), scope, scene);
        } else if (node instanceof Parent && !(node instanceof Control)) {
            for (Node child : ((Parent) node).getChildrenUnmodifiable()) sceneControls(child, scope, scene);
        }
    }

    private static String sceneRole(Control control) {
        if (control instanceof Label) return "label";
        if (control instanceof TextInputControl) return "textbox";
        if (control instanceof CheckBox) return "checkbox";
        if (control instanceof RadioButton) return "radio";
        if (control instanceof ToggleButton) return "toggle";
        if (control instanceof ButtonBase) return "button";
        if (control instanceof ComboBox) return "combobox";
        if (control instanceof ListView) return "list";
        if (control instanceof TableView) return "table";
        if (control instanceof TreeView) return "tree";
        if (control instanceof Slider) return "slider";
        if (control instanceof Spinner) return "spinbox";
        if (control instanceof DatePicker) return "date";
        if (control instanceof ProgressIndicator) return "progressbar";
        if (control instanceof TitledPane) return "group";
        return "";
    }

    private void addSceneState(List<Map<String, Object>> records) {
        Map<String, List<Control>> scene = new LinkedHashMap<>();
        sceneControls(stage.getScene().getRoot(), "", scene);
        Set<Control> registered = Collections.newSetFromMap(new IdentityHashMap<>());
        controls.forEach(entry -> registered.add(entry.control));
        for (Map.Entry<String, List<Control>> scope : scene.entrySet()) {
            String path = scope.getKey();
            Map<Node, List<Label>> captions = new IdentityHashMap<>();
            for (Control node : scope.getValue()) {
                if (node instanceof Label && ((Label) node).getLabelFor() != null) {
                    Label label = (Label) node;
                    captions.computeIfAbsent(label.getLabelFor(), target -> new ArrayList<>()).add(label);
                }
            }
            for (Control node : scope.getValue()) {
                if (registered.contains(node) || (node instanceof Label && ((Label) node).getLabelFor() != null)) continue;
                String role = sceneRole(node);
                if (role.isEmpty()) continue;
                List<Label> links = captions.getOrDefault(node, Collections.emptyList());
                Label caption = links.size() == 1 ? links.get(0) : null;
                String label = sceneName(node, caption);
                if (node instanceof Label && controls.stream().anyMatch(entry -> entry.tab.equals(path)
                        && entry.role.equals("label") && entry.label.equals(label))) continue;
                Map<String, Object> fields = state(new Entry(path, role, label, node));
                if (caption != null) fields.put("caption", caption.getText());
                fields.put("class", node.getClass().getName());
                fields.put("native_role", node.getAccessibleRole().name());
                if (node.getId() != null && !node.getId().isBlank()) fields.put("automation_id", node.getId());
                Map<String, Object> row = new LinkedHashMap<>();
                row.put("role", role);
                row.put("tab", path);
                row.put("label", label);
                row.put("scene_graph", true);
                row.put("fields", fields);
                records.add(row);
            }
        }
    }

    private static String sceneName(Control node, Label caption) {
        String printed = node instanceof Labeled ? ((Labeled) node).getText() : null;
        for (String candidate : Arrays.asList(caption == null ? null : caption.getText(),
                node.getAccessibleText(), printed, node.getId())) {
            if (candidate != null && !candidate.isBlank()) return candidate;
        }
        return "";
    }

    private static void options(Map<String, Object> data, List<String> values, String selected) {
        data.put("options", values);
        data.put("options_coverage", "complete");
        data.put("selection", selected == null ? Collections.emptyList() : Collections.singletonList(selected));
    }

    private static void treeEntries(TreeItem<String> item, String parent, Map<String, TreeItem<String>> entries) {
        String path = parent.isEmpty() ? item.getValue() : parent + " › " + item.getValue();
        entries.put(path, item);
        for (TreeItem<String> child : item.getChildren()) treeEntries(child, path, entries);
    }

    private String lastSnapshot;

    private void publish() {
        List<Map<String, Object>> records = new ArrayList<>();
        Map<String, Object> window = new LinkedHashMap<>();
        Map<String, Object> windowFields = new LinkedHashMap<>();
        window.put("role", "window");
        window.put("fields", windowFields);
        windowFields.put("bounds", Arrays.asList(stage.getX(), stage.getY(), stage.getWidth(), stage.getHeight()));
        windowFields.put("app_version", VERSION);
        records.add(window);
        addTabState(records, tabs, "", true);
        addTabState(records, nested, "Advanced \u203a ", currentTab().startsWith("Advanced \u203a "));
        for (Entry entry : controls) {
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("tab", entry.tab);
            row.put("role", entry.role);
            row.put("label", entry.label);
            Object panel = entry.control.getProperties().get("fixture_panel");
            if (panel != null) row.put("panel", panel);
            row.put("fields", state(entry));
            records.add(row);
        }
        addSceneState(records);
        String snapshot = json(records);
        if (snapshot.equals(lastSnapshot)) return;
        try {
            write(model, snapshot);
            lastSnapshot = snapshot;
        } catch (IOException ignored) {
            // A missing or unwritable session directory is reported by the reader.
        }
    }

    private static void addTabState(List<Map<String, Object>> records, TabPane pane, String prefix, boolean visible) {
        for (Tab tab : pane.getTabs()) {
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("tab", prefix + tab.getText());
            row.put("role", "tabitem");
            row.put("label", tab.getText());
            Map<String, Object> fields = new LinkedHashMap<>();
            fields.put("visible", visible);
            fields.put("enabled", !tab.isDisable());
            fields.put("selected", visible && tab.isSelected());
            row.put("fields", fields);
            records.add(row);
        }
    }

    private void handleRequest() {
        if (!Files.isRegularFile(actions)) return;
        try {
            List<String> lines = Files.readAllLines(actions, StandardCharsets.US_ASCII);
            Files.delete(actions);
            if (lines.size() != 7 && lines.size() != 8) return;
            String[] fields = lines.stream().map(line -> new String(Base64.getDecoder().decode(line), StandardCharsets.UTF_8))
                    .toArray(String[]::new);
            String token = fields[6];
            if (!token.matches("[a-f0-9]{32}")) return;
            boolean done = TITLE.equals(fields[0])
                    && execute(fields[1], fields[2], fields[3], fields[4], fields[5], fields.length == 8 ? fields[7] : null);
            publish();
            write(actions.resolveSibling(token + ".reply"), done ? "ok" : "rejected");
        } catch (IOException | IllegalArgumentException ignored) {
            // The request uses a private session directory and is bounded by a timeout.
        }
    }

    @SuppressWarnings("unchecked")
    private boolean execute(String panel, String label, String role, String action, String value, String tab) {
        if ("focus".equals(action) && "window".equals(role) && TITLE.equals(label) && panel.isEmpty()) {
            if (!stage.isShowing()) return false;
            focusStage();
            return true;
        }
        if ("reveal".equals(action)) outline.setVisible(false);
        if ("reveal".equals(action) && "window".equals(role) && TITLE.equals(label)) {
            return panel.isEmpty() && showOutline(stage.getScene().getRoot(), value);
        }
        if (("navigate".equals(action) || "reveal".equals(action)) && "tabitem".equals(role)) {
            if (!panel.isEmpty() || (tab != null && !tab.equals(label))) return false;
            String[] path = label.split(" \u203a ");
            if (path.length == 2 && (!"Advanced".equals(path[0]) || !selectTab(nested, path[1]))) return false;
            if (path.length > 2 || !selectTab(tabs, path[0])) return false;
            if ("navigate".equals(action)) return true;
            stage.getScene().getRoot().applyCss();
            stage.getScene().getRoot().layout();
            TabPane pane = path.length == 2 ? nested : tabs;
            String selector = ".fixture-tab-" + path[path.length - 1].toLowerCase(Locale.ROOT);
            Set<Node> headers = pane.lookupAll(selector);
            return headers.size() == 1 && showOutline(headers.iterator().next(), value);
        }
        Entry entry = null;
        String activeTab = currentTab();
        if (tab != null && !tab.equals(activeTab)) return false;
        for (Entry candidate : controls) {
            if (candidate.role.equals(role) && candidate.label.equals(label) && candidate.tab.equals(activeTab)
                    && panel.equals(candidate.control.getProperties().getOrDefault("fixture_panel", ""))) {
                if (entry != null) return false;
                entry = candidate;
            }
        }
        if (entry == null) return false;
        if ("reveal".equals(action)) return showOutline(entry.control, value);
        if (entry.control.isDisabled()) return false;
        Control node = entry.control;
        switch (action) {
            case "text": case "clear":
                if (!(node instanceof TextInputControl) || !((TextInputControl) node).isEditable()) return false;
                ((TextInputControl) node).setText("clear".equals(action) ? "" : value);
                return true;
            case "click":
                if (!(node instanceof ButtonBase) || (saving && "Apply".equals(label))) return false;
                ((ButtonBase) node).fire();
                return true;
            case "check": case "uncheck":
                if (!(node instanceof CheckBox)) return false;
                ((CheckBox) node).setSelected("check".equals(action));
                return true;
            case "expand": case "collapse": case "select":
                if (node instanceof TreeView) {
                    TreeView<String> tree = (TreeView<String>) node;
                    Map<String, TreeItem<String>> entries = new LinkedHashMap<>();
                    treeEntries(tree.getRoot(), "", entries);
                    TreeItem<String> target = entries.get(value);
                    if (target == null) return false;
                    if ("select".equals(action)) {
                        for (TreeItem<String> parent = target.getParent(); parent != null; parent = parent.getParent()) {
                            parent.setExpanded(true);
                        }
                        tree.getSelectionModel().select(target);
                        tree.scrollTo(tree.getRow(target));
                        tree.requestFocus();
                    } else {
                        if (target.isLeaf()) return false;
                        target.setExpanded("expand".equals(action));
                    }
                    return true;
                }
                if (!"select".equals(action)) return false;
                if (node instanceof ComboBox) {
                    ComboBox<String> box = (ComboBox<String>) node;
                    if (Collections.frequency(box.getItems(), value) != 1) return false;
                    box.getSelectionModel().select(value);
                    return true;
                }
                if (!(node instanceof ListView)) return false;
                ListView<String> list = (ListView<String>) node;
                if (Collections.frequency(list.getItems(), value) != 1) return false;
                list.getSelectionModel().select(value);
                list.scrollTo(list.getSelectionModel().getSelectedIndex());
                list.requestFocus();
                return true;
            case "increment": case "decrement":
                if (!(node instanceof Spinner)) return false;
                if ("increment".equals(action)) ((Spinner<?>) node).increment();
                else ((Spinner<?>) node).decrement();
                return true;
            case "value":
                try {
                    if (node instanceof DatePicker) {
                        ((DatePicker) node).setValue(java.time.LocalDate.parse(value));
                    } else if (node instanceof Slider) {
                        int position = Integer.parseInt(value);
                        Slider slider = (Slider) node;
                        if (position < slider.getMin() || position > slider.getMax()) return false;
                        slider.setValue(position);
                    } else if (node instanceof Spinner) {
                        int number = Integer.parseInt(value);
                        SpinnerValueFactory.IntegerSpinnerValueFactory range =
                                (SpinnerValueFactory.IntegerSpinnerValueFactory) ((Spinner<?>) node).getValueFactory();
                        if (number < range.getMin() || number > range.getMax()) return false;
                        range.setValue(number);
                    } else return false;
                    return true;
                } catch (IllegalArgumentException | java.time.DateTimeException badInput) {
                    return false;
                }
            default: return false;
        }
    }

    private boolean showOutline(Node target, String duration) {
        final int milliseconds;
        try {
            milliseconds = Integer.parseInt(duration);
        } catch (NumberFormatException invalid) {
            return false;
        }
        if (milliseconds < 100 || milliseconds > 60000 || !target.isVisible() ||
                target.getScene() != stage.getScene() || !stage.isShowing()) return false;
        focusStage();
        stage.getScene().getRoot().layout();
        Bounds bounds = overlay.sceneToLocal(target.localToScene(target.getBoundsInLocal()));
        double inset = target == stage.getScene().getRoot() ? 3 : 0;
        if (bounds.getWidth() <= 2 * inset || bounds.getHeight() <= 2 * inset) return false;
        outlineTimer.stop();
        outline.setX(bounds.getMinX() + inset);
        outline.setY(bounds.getMinY() + inset);
        outline.setWidth(bounds.getWidth() - 2 * inset);
        outline.setHeight(bounds.getHeight() - 2 * inset);
        outline.setVisible(true);
        outlineTimer.setDuration(Duration.millis(milliseconds));
        outlineTimer.playFromStart();
        return true;
    }

    private void focusStage() {
        stage.setIconified(false);
        stage.toFront();
        stage.requestFocus();
    }

    private static void write(Path path, String text) throws IOException {
        Path temp = path.resolveSibling(path.getFileName() + ".tmp");
        Files.write(temp, text.getBytes(StandardCharsets.UTF_8));
        Files.move(temp, path, StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE);
    }

    private static String json(Object value) {
        if (value instanceof Map) {
            StringJoiner join = new StringJoiner(",", "{", "}");
            ((Map<?, ?>) value).forEach((key, item) -> join.add(json(key) + ":" + json(item)));
            return join.toString();
        }
        if (value instanceof Iterable) {
            StringJoiner join = new StringJoiner(",", "[", "]");
            ((Iterable<?>) value).forEach(item -> join.add(json(item)));
            return join.toString();
        }
        if (value instanceof String) {
            StringBuilder escaped = new StringBuilder("\"");
            for (char c : ((String) value).toCharArray()) {
                if (c == '"' || c == '\\') escaped.append('\\').append(c);
                else if (c < 32) escaped.append(String.format("\\u%04x", (int) c));
                else escaped.append(c);
            }
            return escaped.append('"').toString();
        }
        return String.valueOf(value);
    }

    static class Entry {
        final String tab, role, label;
        final Control control;

        Entry(String tab, String role, String label, Control control) {
            this.tab = tab;
            this.role = role;
            this.label = label;
            this.control = control;
        }
    }

    public static void main(String[] arguments) {
        launch(FxPlayground.class, arguments);
    }
}
