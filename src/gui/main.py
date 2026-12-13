"""Application entry point for the Double-Slit Experiment Simulator GUI."""

from src.gui.main_window import MainWindow


def main() -> None:
    """Launch the interactive desktop application."""
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
