"""Exercise 4: Two Dice — PySide6 GUI with embedded Matplotlib sum distribution chart."""

from pathlib import Path
import sys

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

DICE_ASSETS_DIR = Path(__file__).resolve().parent / "assets" / "dice"
DICE_DISPLAY_SIZE = 120


class TwoDiceWindow(QMainWindow):
    """Main window for rolling two dice and plotting the sum frequency distribution."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Two Dice — Sum Frequency Distribution")
        self.resize(780, 620)
        self.setMinimumSize(640, 520)

        # 11 counters for sums 2 through 12 (index = sum - 2)
        self.sum_counts: list[int] = [0] * 11

        # Load and scale all six dice face images once at startup
        self.dice_pixmaps: list[QPixmap] = self._load_dice_pixmaps()

        self._build_ui()
        self.update_chart()

    def _load_dice_pixmaps(self) -> list[QPixmap]:
        pixmaps: list[QPixmap] = []
        for face in range(1, 7):
            image_path = DICE_ASSETS_DIR / f"dice_{face}.png"
            pixmap = QPixmap(str(image_path))
            if pixmap.isNull():
                raise FileNotFoundError(f"Failed to load dice image: {image_path}")
            scaled = pixmap.scaled(
                DICE_DISPLAY_SIZE,
                DICE_DISPLAY_SIZE,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            pixmaps.append(scaled)
        return pixmaps

    def _build_ui(self) -> None:
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(18, 16, 18, 16)
        main_layout.setSpacing(14)

        # Dice display row
        dice_layout = QHBoxLayout()
        dice_layout.setSpacing(28)
        dice_layout.addStretch()

        self.die1_label = self._create_die_label()
        self.die2_label = self._create_die_label()
        dice_layout.addWidget(self.die1_label)
        dice_layout.addWidget(self.die2_label)
        dice_layout.addStretch()
        main_layout.addLayout(dice_layout)

        # Controls row
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        buttons_layout.addStretch()

        self.throw_button = QPushButton("Throw the Dice")
        self.throw_button.setMinimumWidth(150)
        self.throw_button.setMinimumHeight(36)
        self.throw_button.clicked.connect(self.throw_dice)

        self.reset_button = QPushButton("Start Over")
        self.reset_button.setMinimumWidth(130)
        self.reset_button.setMinimumHeight(36)
        self.reset_button.clicked.connect(self.start_over)

        buttons_layout.addWidget(self.throw_button)
        buttons_layout.addWidget(self.reset_button)
        buttons_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        # Embedded Matplotlib figure, canvas, and axes created once
        self.figure = Figure(figsize=(7.2, 4.0), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.ax = self.figure.add_subplot(111)
        main_layout.addWidget(self.canvas, stretch=1)

    @staticmethod
    def _create_die_label() -> QLabel:
        label = QLabel()
        label.setFixedSize(DICE_DISPLAY_SIZE + 16, DICE_DISPLAY_SIZE + 16)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet(
            "QLabel {"
            "  background-color: #f8fafc;"
            "  border: 1px solid #cbd5e1;"
            "  border-radius: 12px;"
            "}"
        )
        return label

    def throw_dice(self) -> None:
        """Roll two dice, update both dice images, increment the matching sum counter, and redraw."""
        die1, die2 = np.random.randint(1, 7, size=2)
        self.die1_label.setPixmap(self.dice_pixmaps[int(die1) - 1])
        self.die2_label.setPixmap(self.dice_pixmaps[int(die2) - 1])

        total = int(die1 + die2)
        self.sum_counts[total - 2] += 1
        self.update_chart()

    def start_over(self) -> None:
        """Reset all 11 sum counters, clear both dice displays, and redraw the empty chart."""
        self.sum_counts = [0] * 11
        self.die1_label.clear()
        self.die2_label.clear()
        self.update_chart()

    def update_chart(self) -> None:
        """Clear and redraw the sum frequency bar chart on the existing canvas."""
        sums = range(2, 13)
        self.ax.clear()
        self.ax.bar(sums, self.sum_counts, color="#2b6cb0", edgecolor="#1a365d", width=0.72)
        self.ax.set_title("Frequency of Two-Dice Sums (2–12)", fontsize=12, pad=10)
        self.ax.set_xlabel("Sum of Two Dice", fontsize=10.5)
        self.ax.set_ylabel("Frequency", fontsize=10.5)
        self.ax.set_xticks(list(sums))
        self.ax.set_xlim(1.3, 12.7)
        self.ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        max_count = max(self.sum_counts)
        self.ax.set_ylim(0, max(5, max_count + 1))
        self.ax.grid(axis="y", linestyle=":", alpha=0.55)
        self.figure.tight_layout()
        self.canvas.draw()


def main() -> None:
    app = QApplication(sys.argv)
    window = TwoDiceWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
