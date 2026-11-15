"""[B] Nút của cây MCTS."""


class Node:
    def __init__(self, move=None, parent=None, player=None, untried_moves=None):
        self.move = move                  # nước đi dẫn tới nút này (gốc: None)
        self.parent = parent
        self.player = player              # người VỪA đi nước `move` (gốc: đối thủ của người sắp đi)
        self.children = []
        self.untried_moves = list(untried_moves or [])
        self.W = 0.0                      # tổng điểm theo góc nhìn của `player`
        self.N = 0                        # số lần nút được thăm

    def is_fully_expanded(self):
        # Đã thử hết mọi nước đi từ nút này (mọi nước đều đã có nút con).
        return len(self.untried_moves) == 0

    def is_terminal(self):
        # Nút kết thúc: không còn nước chưa thử và cũng không có con.
        # (Khi tạo nút mà ván đã kết thúc, phải truyền untried_moves=[].)
        return len(self.untried_moves) == 0 and len(self.children) == 0

    def win_rate(self):
        return self.W / self.N if self.N else 0.0