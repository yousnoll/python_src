

import unittest


class TestTrial(unittest.TestCase):
    def test_tuple_in(self):
        container: tuple[int, ...] = (1,2,3)

        self.assertIn(1, container)
        self.assertIn(2, container)
        self.assertIn(3, container)

        # これはできないものらしい？
        # self.assertIn((1, 2), container)
        # self.assertIn((2, 3), container)
        # self.assertIn((1, 3), container)
        # self.assertIn((1, 2, 3), container)

    def test_set_in(self):
        container: set[int] = {1,2,3}
        
        self.assertIn(1, container)
        self.assertIn(2, container)
        self.assertIn(3, container)

        # self.assertIn({1, 2}, container)
        # self.assertIn({2, 3}, container)
        # self.assertIn({1, 3}, container)
        # self.assertIn({1, 2, 3}, container)

    # NOTE: Predicate を整理
    # Predicate に渡されるのは行の特定列の値
    # つまり Predicate(RawState) の形
    # 例えば、RawState(CAUTION, WARNING, ERROR) が対象になりえる。
    # そもそも Predicate は Contains なのか？
    # 指定した値が、選択項目のいずれかであればOK
    # arg in selection values の形
    # この形は自然だよな？

    # RawState の場合は逆転すんのかな
    # 指定した値の中に、選択したものあ含まれているか？だもんな

    # やはり値として、優先度が最も高い値に準拠するべきなのでは？
    # 比較系はすべてそれに準拠すれば、大体解決するだろう。
    # 他の状態はオマケというか

    # for v in selection_values:
    #    if arg == v:
    #        一致