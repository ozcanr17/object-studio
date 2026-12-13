import java.awt.Button;
import java.awt.Canvas;
import java.awt.Checkbox;
import java.awt.Choice;
import java.awt.Color;
import java.awt.Component;
import java.awt.image.BufferedImage;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import javax.accessibility.AccessibleComponent;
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
    private static String hex(Color color) {
        return color == null ? "" : String.format("#%06x", color.getRGB() & 0xffffff);
    }

    // Publish only what this fixture's own controls expose. JAB descriptions are bounded.
    private static void describe(Component component) {
        AccessibleComponent accessible = component.getAccessibleContext().getAccessibleComponent();
        StringBuilder data = new StringBuilder("os-awt:")
            .append(hex(accessible.getForeground())).append(":").append(hex(accessible.getBackground()));
        if (component instanceof Label) {
            data.append(":").append(Base64.getEncoder().encodeToString(
                ((Label) component).getText().getBytes(StandardCharsets.UTF_8)));
        } else if (component instanceof Choice) {
            Choice choice = (Choice) component;
            data.append(":").append(choice.getSelectedIndex()).append(":").append(choice.getItemCount());
            for (int i = 0; i < choice.getItemCount(); i++) {
                data.append(":").append(Base64.getEncoder().encodeToString(
                    choice.getItem(i).getBytes(StandardCharsets.UTF_8)));
            }
        }
        component.getAccessibleContext().setAccessibleDescription(data.length() < 1024 ? data.toString() : null);
    }

    private static class SampleCanvas extends Canvas {
        @Override
        public void paint(Graphics graphics) {
            if (getWidth() < 42 || getHeight() < 38) return;
            BufferedImage image = new BufferedImage(getWidth(), getHeight(), BufferedImage.TYPE_INT_RGB);
            Graphics buffer = image.getGraphics();
            try {
                buffer.setColor(getBackground());
                buffer.fillRect(0, 0, getWidth(), getHeight());
                buffer.setColor(Color.BLUE);
                buffer.fillOval(12, 8, 28, 28);
            } finally {
                buffer.dispose();
            }
            graphics.drawImage(image, 0, 0, null);
            getAccessibleContext().setAccessibleDescription("os-awt-pixels:"
                + hex(new Color(image.getRGB(2, 2))) + ":" + hex(new Color(image.getRGB(26, 22))));
        }
    }

    private static void show() {
        Frame window = new Frame("Settings Window · AWT");
        window.getAccessibleContext().setAccessibleName(window.getTitle());
        window.setLayout(new GridLayout(0, 2, 8, 8));
        TextField name = new TextField("Sample");
        name.getAccessibleContext().setAccessibleName("Name");
        Choice choice = new Choice();
        choice.getAccessibleContext().setAccessibleName("Mode");
        choice.add("Default");
        choice.add("Alternative");
        choice.addItemListener(event -> describe(choice));
        Checkbox enabled = new Checkbox("Enabled", true);
        enabled.getAccessibleContext().setAccessibleName("Enabled");
        Label status = new Label("Ready");
        status.getAccessibleContext().setAccessibleName("Status");
        Button apply = new Button("Apply");
        status.setBackground(new Color(0xa52336));
        status.setForeground(Color.WHITE);
        apply.addActionListener(event -> {
            status.setText("Applied: " + name.getText());
            status.setBackground(new Color(0x16734e));
            describe(status);
        });
        Canvas canvas = new SampleCanvas();
        canvas.getAccessibleContext().setAccessibleName("Color canvas");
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
        for (Component component : window.getComponents()) {
            if (component != canvas) describe(component);
        }
    }

    public static void main(String[] args) {
        EventQueue.invokeLater(AwtPlayground::show);
    }
}
