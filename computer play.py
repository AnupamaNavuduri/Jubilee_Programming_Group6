class BotPlayer(Player):
    def play_turn(self, game):
        steps = []
        game.bot_steps[self.name] = steps
        print("bot start:")

        # 辅助：找手牌里任意一个合法 group（长度>=3）
        def find_valid_group(hand):
            from itertools import combinations
            # 先搜同数字 set
            count_by_num = {}
            for c in hand:
                count_by_num.setdefault(c.number, []).append(c)
            for num, cards in count_by_num.items():
                if len(cards) >= 3:
                    return cards[:3]
            
            sorted_hand = sorted(hand, key=lambda x: x.number)
            n = len(sorted_hand)
            
            for start in range(n):
                for end in range(start + 2, n):
                    window = sorted_hand[start:end+1]
                    nums = [c.number for c in window]
                    if nums == list(range(nums[0], nums[-1] + 1)):
                        colors = {c.color for c in window}
                        if len(colors) <= 2:
                            return window
            return None

        # 反复打 group 直到没有
        def dump_all_groups():
            while True:
                group = find_valid_group(self.hand)
                if group is None:
                    break
                if not game.allowed("Discard Group", group):
                    break
                game.play("Discard Group", group, None)
                steps.append(f"Discarded a group of {len(group)} cards.")
                if game.winner is not None:
                    return True
            return False

        # 第一步：打完所有现成 group
        if dump_all_groups():
            return

        # 第二步：尝试偷牌，
        took = False
        for target_idx, target_player in enumerate(game.players):
            if target_idx == game.current:
                continue
            for card in target_player.hand:
                # 这里才是 Take Card 的正确校验
                if game.allowed("Take Card", [card], target_idx):
                    temp_hand = self.hand + [card]
                    needed_group = find_valid_group(temp_hand)
                    if needed_group is not None:
                        print(f"trying take card: {card} from {target_player.name}")
                        game.play("Take Card", [card], target_idx)
                        steps.append(f"Took {card} from {target_player.name}.")
                        took = True
                        # 偷完继续清 group
                        if dump_all_groups():
                            return
                        break
            if took:
                break

        # 第三步：Discard One 最多两次
        discard_count = 0
        while discard_count < 2:
            chosen = None
            for c in self.hand:
                if game.allowed("Discard One", [c]):
                    chosen = c
                    break
            if chosen is None:
                break
            game.play("Discard One", [chosen], None)
            steps.append(f"Discarded {chosen}.")
            discard_count += 1
            if game.winner is not None:
                return

        
        steps.append("Passed.")
        return