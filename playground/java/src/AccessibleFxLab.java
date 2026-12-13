import java.awt.Dimension;
import java.awt.Graphics;
import java.util.LinkedHashMap;
import java.util.Map;
import javax.accessibility.AccessibleContext;
import javax.swing.*;
import javafx.animation.Animation;
import javafx.animation.KeyFrame;
import javafx.animation.Timeline;
import javafx.application.Platform;
import javafx.embed.swing.JFXPanel;
import javafx.geometry.Bounds;
import javafx.scene.Node;
import javafx.scene.control.*;
import javafx.util.Duration;

/**
 * Independent Linux lab entry. Only the FX scene is rendered. The embedded
 * scene publishes accessible peers to the Java Accessibility API, so the
 * system Java ATK Wrapper can serve standard AT-SPI clients. No file RPC.
 */
public final class AccessibleFxLab extends JFXPanel implements javax.accessibility.Accessible {
    private final Map<FxPlayground.Entry, JComponent> peers = new LinkedHashMap<>();
    private Timeline pulse;
    private volatile boolean pending;

    private AccessibleFxLab() {
        setPreferredSize(new Dimension(870, 620));
        setLayout(null);
    }

    @Override public AccessibleContext getAccessibleContext() {
        if (accessibleContext == null) accessibleContext = new AccessibleJComponent() {};
        return accessibleContext;
    }

    // Peers expose semantics and bounds only. Native mouse events go to FX.
    @Override protected void paintChildren(Graphics g) {}
    @Override public java.awt.Component findComponentAt(int x, int y) { return this; }
    @Override public java.awt.Component getComponentAt(int x, int y) { return this; }

    private static class TextPeer extends JTextField {
        private final TextInputControl field;
        TextPeer(TextInputControl field) { this.field = field; }

        @Override public AccessibleContext getAccessibleContext() {
            if (accessibleContext == null) accessibleContext = new AccessibleJTextField() {
                @Override public void setTextContents(String value) {
                    Platform.runLater(() -> {
                        if (field.isEditable() && !field.isDisabled() && showing(field)) field.setText(value);
                    });
                }
            };
            return accessibleContext;
        }
    }

    private static boolean showing(Node node) {
        for (Node n = node; n != null; n = n.getParent()) if (!n.isVisible()) return false;
        return node.getScene() != null && node.getScene().getWindow() != null;
    }

    private JComponent createPeer(FxPlayground.Entry entry) {
        Control fx = entry.control;
        JComponent peer;
        if (fx instanceof TextInputControl) peer = new TextPeer((TextInputControl) fx);
        else if (fx instanceof ButtonBase) {
            // Never update an accessibility peer optimistically. Only the next
            // observation of the FX control can acknowledge a state change.
            Runnable fire = () -> Platform.runLater(() -> {
                if (showing(fx) && !fx.isDisabled()) ((ButtonBase) fx).fire();
            });
            if (fx instanceof CheckBox) peer = new JCheckBox() {
                @Override public void doClick(int millis) { fire.run(); }
            };
            else if (fx instanceof RadioButton) peer = new JRadioButton() {
                @Override public void doClick(int millis) { fire.run(); }
            };
            else if (fx instanceof ToggleButton) peer = new JToggleButton() {
                @Override public void doClick(int millis) { fire.run(); }
            };
            else peer = new JButton() {
                @Override public void doClick(int millis) { fire.run(); }
            };
        } else peer = new JLabel();
        peer.setFocusable(false);
        peer.getAccessibleContext().setAccessibleName(entry.label);
        return peer;
    }

    private void refresh(FxPlayground app) {
        if (pending) return;
        pending = true;
        String tab = app.currentTab();
        Map<FxPlayground.Entry, Runnable> updates = new LinkedHashMap<>();
        for (FxPlayground.Entry entry : app.controls) {
            Control fx = entry.control;
            if (!showing(fx) || !entry.tab.equals(tab)) continue;
            if (!(fx instanceof TextInputControl || fx instanceof ButtonBase || fx instanceof Label)) continue;
            Bounds b = fx.localToScene(fx.getBoundsInLocal());
            boolean enabled = !fx.isDisabled();
            boolean editable = fx instanceof TextInputControl && ((TextInputControl) fx).isEditable();
            boolean selected = fx instanceof CheckBox ? ((CheckBox) fx).isSelected() :
                    fx instanceof ToggleButton && ((ToggleButton) fx).isSelected();
            String value = fx instanceof TextInputControl ? ((TextInputControl) fx).getText() :
                    fx instanceof Labeled ? ((Labeled) fx).getText() : entry.label;
            updates.put(entry, () -> {
                JComponent peer = peers.computeIfAbsent(entry, this::createPeer);
                if (peer.getParent() == null) add(peer);
                peer.setBounds((int)b.getMinX(), (int)b.getMinY(), (int)b.getWidth(), (int)b.getHeight());
                peer.setEnabled(enabled);
                if (peer instanceof TextPeer) {
                    TextPeer text = (TextPeer) peer;
                    text.setEditable(editable);
                    if (!text.getText().equals(value)) text.setText(value);
                } else if (peer instanceof AbstractButton) {
                    AbstractButton button = (AbstractButton) peer;
                    button.setSelected(selected);
                    button.setText(value);
                } else if (peer instanceof JLabel) ((JLabel)peer).setText(value);
            });
        }
        SwingUtilities.invokeLater(() -> {
            try {
                getAccessibleContext().setAccessibleDescription("os-tab-scope:" + tab);
                peers.forEach((entry, peer) -> {
                    if (!updates.containsKey(entry) && peer.getParent() == this) remove(peer);
                });
                updates.values().forEach(Runnable::run);
            } finally { pending = false; }
        });
    }

    public static void main(String[] args) {
        Platform.startup(() -> {});
        SwingUtilities.invokeLater(() -> {
            JFrame frame = new JFrame("Settings Window · JavaFX");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            AccessibleFxLab panel = new AccessibleFxLab();
            frame.add(panel);
            frame.pack();
            frame.setLocationRelativeTo(null);
            frame.setVisible(true);
            Platform.runLater(() -> {
                FxPlayground app = new FxPlayground();
                panel.setScene(app.createScene());
                panel.pulse = new Timeline(new KeyFrame(Duration.millis(160), event -> panel.refresh(app)));
                panel.pulse.setCycleCount(Animation.INDEFINITE);
                panel.pulse.play();
            });
        });
    }
}
