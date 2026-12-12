import sys


def main():
    if sys.argv[1:2] == ["--fixture"]:
        from object_studio.fixture_registry import main as launch_fixture
        return launch_fixture(sys.argv[2:])
    try:
        from PyQt5 import QtCore, QtGui, QtWidgets
    except ImportError as error:
        print("PyQt5 bulunamadı. Kurulum için docs/offline_setup.md dosyasına bakın.\n{}".format(error), file=sys.stderr)
        return 1
    from object_studio.ui import APP_ICON, Studio

    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps)
    application = QtWidgets.QApplication(sys.argv)
    application.setStyle("Fusion")
    application.setOrganizationName("Object Studio")
    application.setApplicationName("Object Studio")
    application.setWindowIcon(QtGui.QIcon(str(APP_ICON)))
    studio = Studio()
    studio.show()
    return application.exec_()


if __name__ == "__main__":
    sys.exit(main())
