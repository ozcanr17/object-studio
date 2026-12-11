import sys


def main():
    try:
        from PyQt5 import QtCore, QtWidgets
    except ImportError as error:
        print("PyQt5 bulunamadı. Kurulum için docs/offline_setup.md dosyasına bakın.\n{}".format(error), file=sys.stderr)
        return 1
    from object_studio.ui import Studio

    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_EnableHighDpiScaling)
    QtCore.QCoreApplication.setAttribute(QtCore.Qt.AA_UseHighDpiPixmaps)
    application = QtWidgets.QApplication(sys.argv)
    application.setStyle("Fusion")
    application.setOrganizationName("Object Studio")
    application.setApplicationName("Object Studio")
    translation = QtCore.QTranslator(application)
    if translation.load("qtbase_tr", QtCore.QLibraryInfo.location(QtCore.QLibraryInfo.TranslationsPath)):
        application.installTranslator(translation)
    studio = Studio()
    studio.show()
    return application.exec_()


if __name__ == "__main__":
    sys.exit(main())
