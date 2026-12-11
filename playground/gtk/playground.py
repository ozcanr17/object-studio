import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def main():
    window = Gtk.Window(title="Settings Window · GTK")
    window.set_default_size(450, 260)
    window.connect("destroy", Gtk.main_quit)
    tabs = Gtk.Notebook()
    general = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=16)
    name = Gtk.Entry()
    name.get_accessible().set_name("Name")
    enabled = Gtk.CheckButton(label="Enabled")
    status = Gtk.Label()
    apply = Gtk.Button(label="Apply")
    reset = Gtk.Button(label="Reset")
    theme = Gtk.ComboBoxText()
    theme.get_accessible().set_name("Theme")
    for item in ("Dark Mode", "Light Mode", "System Default"):
        theme.append_text(item)

    def reset_form(button):
        name.set_text("Sample")
        enabled.set_active(True)
        theme.set_active(2)
        status.set_text("Ready")
        tabs.set_current_page(0)

    apply.connect("clicked", lambda button: status.set_text("Applied: " + name.get_text()))
    reset.connect("clicked", reset_form)
    for control in (name, enabled, status, apply, reset):
        general.pack_start(control, False, False, 0)
    tabs.append_page(general, Gtk.Label(label="General"))
    appearance = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=16, spacing=8)
    appearance.pack_start(theme, False, False, 0)
    second_apply = Gtk.Button(label="Apply")
    second_apply.connect("clicked", lambda button: status.set_text(theme.get_active_text()))
    appearance.pack_start(second_apply, False, False, 0)
    tabs.append_page(appearance, Gtk.Label(label="Appearance"))
    window.add(tabs)
    window.show_all()
    reset_form(None)
    Gtk.main()


if __name__ == "__main__":
    main()
