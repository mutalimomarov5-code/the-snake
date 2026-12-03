import sys
import random as r
from PyQt5.QtWidgets import QMainWindow, QFrame, QDesktopWidget, QApplication
from PyQt5.QtCore import Qt, QBasicTimer
from PyQt5.QtGui import QPainter, QColor, QFont  # , QPalette


class Segment:

    SegmentSize = 25

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = QColor(54, 112, 160)

    def drawSegment(self, painter):
        x1, y1, x2, y2 = self.coords()

        painter.fillRect(x1 + 1, y1 + 1, Segment.SegmentSize - 2,
                         Segment.SegmentSize - 2, self.color)

        painter.setPen(self.color.lighter())
        painter.drawLine(x1, y2 - 1, x1, y1)
        painter.drawLine(x1, y1, x2 - 1, y1)

        painter.setPen(self.color.darker())
        painter.drawLine(x1 + 1, y2 - 1, x2 - 1, y2 - 1)
        painter.drawLine(x2 - 1, y2 - 1, x2 - 1, y1 + 1)

    def coords(self):
        x1 = self.x
        y1 = self.y
        x2 = self.x + Segment.SegmentSize
        y2 = self.y + Segment.SegmentSize
        return x1, y1, x2, y2


class Snake:
    def __init__(self, segments):
        self.segments = segments
        self.mapping = {"Down": (0, 1), "Right": (1, 0),
                        "Up": (0, -1), "Left": (-1, 0)}
        self.vector = self.mapping["Right"]

    def move(self):
        for i in range(len(self.segments) - 1, 0, -1):
            self.segments[i].x = self.segments[i - 1].x
            self.segments[i].y = self.segments[i - 1].y
        self.segments[0].x += Segment.SegmentSize * self.vector[0]
        self.segments[0].y += Segment.SegmentSize * self.vector[1]

    def addSegment(self):
        self.segments.append(Segment(self.segments[-1].x, self.segments[-1].y))

    def setDirection(self, dir):
        if self.vector == (self.mapping[dir][0]*-1, self.mapping[dir][1]*-1):
            return
        self.vector = self.mapping[dir]


class Apple(Segment):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.color = QColor(221, 17, 28)


class GameWindow(QMainWindow):

    Width = 800
    Height = 600

    def __init__(self):
        super().__init__()
        self.initUI()


    def initUI(self):

        self.board = Board(self)
        # self.board.start()

        self.board.setGeometry(0, 0, GameWindow.Width, GameWindow.Height)

        self.resize(GameWindow.Width, GameWindow.Height)
        self.center()
        self.setWindowTitle('Snake')

        self.show()

    def center(self):
        screen = QDesktopWidget().screenGeometry()
        size = self.geometry()
        self.move(int((screen.width()-size.width())/2),
                  int((screen.height()-size.height())/2))


class Board(QFrame):

    # BoardWidth = GameWindow.Width // Segment.SegmentSize
    # BoardHeight = GameWindow.Height // Segment.SegmentSize

    def __init__(self, parent):
        super().__init__(parent)
        self.timer = QBasicTimer()

        self.setFocusPolicy(Qt.StrongFocus)
        self.isStarted = False
        self.isPaused = False
        self.start()

    def mousePressEvent(self, event):
        print(event)

    def addApple(self):
        a = [(i, j) for i in range(0, GameWindow.Width, Segment.SegmentSize)
             for j in range(0, GameWindow.Height, Segment.SegmentSize)]

        for i in self.snake.segments:
            if (i.x, i.y) in a:
                a.remove((i.x, i.y))
        coord = r.choice(a)
        return Apple(coord[0], coord[1])

    def start(self):

        self.speed = 200

        s = Segment.SegmentSize
        self.snake = Snake([Segment(i, s) for i in range(s*3, 0, -s)])

        self.apple = self.addApple()
        # self.apple = Apple(
        #     r.randint(0, Board.BoardWidth - 1) * Segment.SegmentSize,
        #     r.randint(0, Board.BoardHeight - 1) * Segment.SegmentSize)

        self.isPaused = False
        self.isStarted = True

        self.timer.start(self.speed, self)

    def pause(self):

        if not self.isStarted:
            return

        self.isPaused = not self.isPaused

        if self.isPaused:
            self.timer.stop()
        else:
            self.timer.start(self.speed, self)

        self.update()

    def stop(self):
        self.isStarted = False
        self.timer.stop()
        self.update()



    def paintEvent(self, event):
        self.setAutoFillBackground(True)
        # p = QPalette()
        # p.setColor(QPalette.Background, QColor(255, 231, 109))
        # self.setPalette(p)
        self.setStyleSheet("background-color:" + QColor(255, 231, 109).name())

        painter = QPainter(self)

        self.apple.drawSegment(painter)

        for seg in self.snake.segments:
            seg.drawSegment(painter)

        if self.isPaused:
            painter.setPen(QColor(0, 0, 0))
            painter.setFont(QFont('Arial Rounded MT Bold', 30))
            painter.drawText(event.rect(), Qt.AlignCenter, "PAUSE")
        elif not self.isStarted:
            painter.setPen(QColor(0, 0, 0))
            painter.setFont(QFont('Arial Rounded MT Bold', 30))
            painter.drawText(event.rect(), Qt.AlignCenter, "GAME OVER")

        painter.end()


    def clickEvent(self, event):
        print(event)


    def timerEvent(self, event):
        if event.timerId() == self.timer.timerId():
            self.snake.move()

            headCoords = self.snake.segments[0].coords()
            appleCoords = self.apple.coords()
            if (headCoords[2] > GameWindow.Width or headCoords[0] < 0 or
                    headCoords[1] < 0 or headCoords[3] > GameWindow.Height):
                self.stop()

            elif headCoords == appleCoords:
                self.snake.addSegment()
                self.apple = self.addApple()
                if self.speed > 99:
                    self.speed -= 5
                    self.timer.start(self.speed, self)
                # self.apple = Apple(
                #    r.randint(0, Board.BoardWidth - 1) * Segment.SegmentSize,
                #    r.randint(0, Board.BoardHeight - 1) * Segment.SegmentSize)

            else:
                for i in range(1, len(self.snake.segments)):
                    if headCoords == self.snake.segments[i].coords():
                        self.stop()
        else:
            super(Board, self).timerEvent(event)
        self.update()

    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Down or key == Qt.Key_S:
            self.snake.setDirection("Down")
        elif key == Qt.Key_Up or key == Qt.Key_W:
            self.snake.setDirection("Up")
        elif key == Qt.Key_Left or key == Qt.Key_A:
            self.snake.setDirection("Left")
        elif key == Qt.Key_Right or key == Qt.Key_D:
            self.snake.setDirection("Right")
        elif key == Qt.Key_N:
            self.start()
        elif key == Qt.Key_P:
            self.pause()
        else:
            super(Board, self).keyPressEvent(event)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    game = GameWindow()
    sys.exit(app.exec_())
