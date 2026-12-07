"""Luật và trạng thái dùng chung cho người chơi, giao diện và AI."""

from dataclasses import dataclass


TRACK_LENGTH = 52
HOME_LENGTH = 6
FINISH = TRACK_LENGTH + HOME_LENGTH - 4
HORSES_PER_PLAYER = 4
YARD = -1
MAX_TURNS = 500
DICE_FACES = (1, 2, 3, 4, 5, 6)
START_OFFSETS = (0, TRACK_LENGTH // 2)


def track_square(player, progress):
    """Đổi số bước riêng của một con ngựa thành ô chung trên đường đua."""
    return (START_OFFSETS[player] + progress) % TRACK_LENGTH


@dataclass(frozen=True, slots=True)
class RaceState:
    """Vị trí mỗi ngựa tính từ ô xuất phát của bên đó. Die = 0 nghĩa là chờ gieo."""

    horses: tuple[tuple[int, ...], ...] = ((YARD,) * HORSES_PER_PLAYER,) * 2
    player: int = 0
    die: int = 0
    turns: int = 0

    def winner(self):
        for player, horses in enumerate(self.horses):
            if all(progress >= FINISH for progress in horses):
                return player
        return None

    def is_terminal(self):
        return self.turns >= MAX_TURNS or self.winner() is not None

    def destinations(self):
        """Trả về {chỉ số ngựa: vị trí đến} cho lần gieo hiện tại."""
        if self.die == 0 or self.is_terminal():
            return {}

        own_horses = self.horses[self.player]
        own_positions = set(own_horses)
        enemy_squares = {
            track_square(1 - self.player, progress)
            for progress in self.horses[1 - self.player]
            if 0 <= progress < TRACK_LENGTH
        }
        moves = {}
        for horse, start in enumerate(own_horses):
            if start == YARD:
                if self.die in (1, 6) and 0 not in own_positions:
                    moves[horse] = 0
                continue

            end = start + self.die
            if end >= TRACK_LENGTH + HOME_LENGTH or end in own_positions:
                continue
            for step in range(start + 1, end):
                if step in own_positions:
                    break
                if step < TRACK_LENGTH and track_square(self.player, step) in enemy_squares:
                    break
            else:
                moves[horse] = end
        return moves

    def legal_moves(self):
        return tuple(self.destinations())

    def with_roll(self, face):
        """Áp dụng mặt xúc xắc đã gieo. Không có nước hợp lệ thì chuyển lượt."""
        if self.die or self.is_terminal():
            raise ValueError("Hiện tại không thể gieo xúc xắc.")
        if type(face) is not int or face not in DICE_FACES:
            raise ValueError("Mặt xúc xắc phải từ 1 đến 6.")

        rolled = RaceState(self.horses, self.player, face, self.turns)
        if rolled.legal_moves():
            return rolled
        return RaceState(self.horses, 1 - self.player, turns=self.turns + 1)

    def play(self, horse):
        """Áp dụng một nước hợp lệ và trả về trạng thái chờ gieo tiếp theo."""
        moves = self.destinations()
        if type(horse) is not int or horse not in moves:
            raise ValueError("Ngựa này không đi được với mặt xúc xắc hiện tại.")

        end = moves[horse]
        horses = [list(side) for side in self.horses]
        horses[self.player][horse] = end
        if end < TRACK_LENGTH:
            square = track_square(self.player, end)
            enemy = horses[1 - self.player]
            for index, progress in enumerate(enemy):
                if 0 <= progress < TRACK_LENGTH and track_square(1 - self.player, progress) == square:
                    enemy[index] = YARD
                    break

        next_player = self.player if self.die == 6 else 1 - self.player
        return RaceState(tuple(tuple(side) for side in horses), next_player, turns=self.turns + 1)
