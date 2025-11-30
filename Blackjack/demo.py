import random

# 牌面定义：A, 2-10, J, Q, K
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
# 每张牌的实际数值（用于计算）
CARD_VALUES = {
    'A': 11,  # A 默认按 11 算，后续可调整
    '2': 2, '3': 3, '4': 4, '5': 5, '6': 6,
    '7': 7, '8': 8, '9': 9, '10': 10,
    'J': 10, 'Q': 10, 'K': 10
}


class Blackjack:
    def __init__(self):
        self.cards = []

    def _calculate_score(self):
        """计算当前手牌的总分，智能处理 A（1 或 11）"""
        total = 0
        aces = 0
        for card in self.cards:
            if card == 'A':
                aces += 1
                total += 11
            else:
                total += CARD_VALUES[card]
        # 如果爆了，把 A 从 11 降为 1
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    def check(self):
        """是否还能继续要牌？只要没爆（<=21）就可以继续"""
        return self._calculate_score() < 21

    def add_card(self):
        """随机抽一张牌加入手牌"""
        card = random.choice(RANKS)
        self.cards.append(card)

    def init_card(self):
        """初始化发两张牌"""
        self.cards = []
        self.add_card()
        self.add_card()

    def score(self):
        """返回当前得分"""
        return self._calculate_score()

    def __str__(self):
        return f"手牌: {self.cards}, 总分: {self.score()}"


class Computer(Blackjack):
    def __init__(self):
        super().__init__()

    def __call__(self):
        """电脑策略：只要分数 < 17，就继续要牌"""
        while self.score() < 17:
            self.add_card()


class Human(Blackjack):
    def __init__(self):
        super().__init__()

    def __call__(self):
        """人类玩家：交互式决定是否要牌"""
        while self.check():
            print(f"你的{self}")
            choice = input("还要牌吗？(y/n): ").strip().lower()
            if choice == 'y':
                self.add_card()
                print(f"你抽到: {self.cards[-1]}")
            elif choice == 'n':
                break
            else:
                print("请输入 y 或 n")
        print(f"最终{self}")

def main():
    print("🃏 欢迎来到 21 点游戏！")
    while True:
        print("\n" + "="*30)
        # 每局新建玩家和电脑实例（或重置手牌）
        human = Human()
        computer = Computer()

        human.init_card()
        computer.init_card()

        print("\n电脑正在思考...")
        computer()
        print(f"电脑的最后一张牌: {computer.cards[-1]}")

        # 玩家行动
        human()

        # 显示结果
        print("\n=== 最终结果 ===")
        print(f"你: {human}")
        print(f"电脑: {computer}")

        player_score = human.score()
        computer_score = computer.score()

        if player_score > 21:
            print(" 你爆了！电脑赢！")
        elif computer_score > 21:
            print(" 电脑爆了！你赢！")
        elif player_score > computer_score:
            print(" 你赢了！")
        elif player_score < computer_score:
            print(" 电脑赢了！")
        else:
            print(" 平局！")

        # 询问是否再玩一局
        print("\n" + "-"*30)
        replay = input("再玩一局吗？(y/n): ").strip().lower()
        if replay != 'y':
            print("谢谢游玩！再见！")
            break
if __name__ == '__main__':
    main()