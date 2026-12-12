import java.awt.Button;
import java.awt.Canvas;
import java.awt.Checkbox;
import java.awt.Choice;
import java.awt.Color;
import java.awt.EventQueue;
import java.awt.Frame;
import java.awt.Graphics;
import java.awt.GridLayout;
import java.awt.Label;
import java.awt.TextField;
import java.awt.event.WindowAdapter;
import java.awt.event.WindowEvent;

/** An independent, standard AWT fixture for accessibility discovery. */
public class AwtPlayground {
    private static void show() {
        Frame window = new Frame("Settings Window · AWT");
        window.setLayout(new GridLayout(0, 2, 8, 8));
        TextField name = new TextField("Sample");
        name.getAccessibleContext().setAccessibleName("Name");
        Choice choice = new Choice();
        choice.getAccessibleContext().setAccessibleName("Mode");
        choice.add("Default");
        choice.add("Alternative");
        Checkbox enabled = new Checkbox("Enabled", true);
        enabled.getAccessibleContext().setAccessibleName("Enabled");
        Label status = new Label("Ready");
        status.getAccessibleContext().setAccessibleName("Status");
        Button apply = new Button("Apply");
        apply.addActionListener(event -> status.setText("Applied: " + name.getText()));
        Canvas canvas = new Canvas() {
            @Override
            public void paint(Graphics graphics) {
                graphics.setColor(Color.BLUE);
                graphics.fillOval(12, 8, 28, 28);
            }
        };
        window.add(new Label("Name"));
        window.add(name);
        window.add(new Label("Mode"));
        window.add(choice);
        window.add(enabled);
        window.add(apply);
        window.add(status);
        window.add(canvas);
        window.addWindowListener(new WindowAdapter() {
            @Override
            public void windowClosing(WindowEvent event) {
                window.dispose();
            }
        });
        window.setSize(420, 240);
        window.setLocationByPlatform(true);
        window.setVisible(true);
    }

    public static void main(String[] args) {
        EventQueue.invokeLater(AwtPlayground::show);
    }
}
