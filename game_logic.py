import random
from player import Player

class Game:
    def __init__(self):
        self.player = Player()
        self.game_over = False
        self.current_scene = "cell"
        self.outcome = ""
        self.outcome_description = ""
        
    def to_dict(self):
        return {
            'player': {
                'inventory': self.player.inventory,
                'health': self.player.health,
                'max_health': self.player.max_health,
                'achievements': self.player.achievements
            },
            'game_over': self.game_over,
            'current_scene': self.current_scene,
            'outcome': self.outcome,
            'outcome_description': self.outcome_description
        }
    
    @classmethod
    def from_dict(cls, data):
        game = cls()
        game.player.inventory = data['player']['inventory']
        game.player.health = data['player']['health']
        game.player.max_health = data['player']['max_health']
        game.player.achievements = data['player']['achievements']
        game.game_over = data['game_over']
        game.current_scene = data['current_scene']
        game.outcome = data['outcome']
        game.outcome_description = data['outcome_description']
        return game
    
    def get_scene_description(self):
        descriptions = {
            "cell": "You wake up in a cold, damp stone cell. The air smells of mildew and something more sinister. The only light comes from a flickering torch outside the iron bars.",
            "corridor": "You step into a dimly lit corridor. The torchlight flickers, casting long shadows. To your left, you hear faint snoring. To your right, the corridor continues into darkness.",
            "guard_room": "You peek into the room and see two sleeping guards. On the table between them is a set of keys and a half-eaten meal.",
            "treasure": "You find a small room filled with treasure! Gold coins, jewels, and artifacts glitter in the dim light. There's also an unlocked door leading outside.",
            "exit": "You find the exit and push the heavy door open. Blinding sunlight hits your face as you step into freedom!"
        }
        return descriptions.get(self.current_scene, "You find yourself in an unknown location.")
    
    def get_current_choices(self):
        choices = {
            "cell": [
                {"text": "Check your pockets", "value": "check_pockets", "sound": "rustle.mp3"},
                {"text": "Examine the cell door", "value": "examine_door", "sound": "door_locked.mp3"},
                {"text": "Look for other exits", "value": "look_exits"},
                {"text": "View Inventory", "value": "inventory"}
            ],
            "corridor": [
                {"text": "Investigate the snoring", "value": "investigate_snoring"},
                {"text": "Move quietly down the corridor", "value": "move_quietly"},
                {"text": "View Inventory", "value": "inventory"}
            ],
            "guard_room": self._get_guard_room_choices(),
            "treasure": [
                {"text": "Take some treasure and leave", "value": "take_treasure", "sound": "coins.mp3"},
                {"text": "Leave immediately without taking anything", "value": "leave_clean"},
                {"text": "Search for a healing potion", "value": "search_potion"},
                {"text": "View Inventory", "value": "inventory"}
            ]
        }
        return choices.get(self.current_scene, [])
    
    def _get_guard_room_choices(self):
        base_choices = [
            {"text": "Try to steal the keys", "value": "steal_keys"},
            {"text": "Back out quietly", "value": "back_out"},
            {"text": "View Inventory", "value": "inventory"}
        ]
        
        if "small dagger" in self.player.inventory:
            base_choices.insert(1, {"text": "Attack the guards with your dagger", 
                                  "value": "attack_guards",
                                  "sound": "fight.mp3"})
        return base_choices
    
    def handle_choice(self, choice):
        response = {
            'message': "",
            'type': "info",
            'sound': None,
            'achievement': None
        }
        
        if self.current_scene == "cell":
            response = self._handle_cell_choice(choice)
        elif self.current_scene == "corridor":
            response = self._handle_corridor_choice(choice)
        elif self.current_scene == "guard_room":
            response = self._handle_guard_room_choice(choice)
        elif self.current_scene == "treasure":
            response = self._handle_treasure_choice(choice)
        
        return response
    
    def _handle_cell_choice(self, choice):
        response = {'type': 'info', 'sound': None, 'achievement': None}
        
        if choice == "check_pockets":
            found_item = random.choice(["rusty key", "nothing", "small dagger"])
            if found_item != "nothing":
                self.player.add_to_inventory(found_item)
                response['message'] = f"You found a {found_item} in your pockets!"
                response['type'] = "success"
                response['sound'] = "item_found.mp3"
                if found_item == "small dagger":
                    if self.player.add_achievement("Armed and Dangerous"):
                        response['achievement'] = "Armed and Dangerous"
            else:
                response['message'] = "You searched your pockets but found nothing useful."
        
        elif choice == "examine_door":
            if "rusty key" in self.player.inventory:
                self.current_scene = "corridor"
                response['message'] = "The rusty key worked! The door creaks open..."
                response['type'] = "success"
                response['sound'] = "door_open.mp3"
                if self.player.add_achievement("First Steps to Freedom"):
                    response['achievement'] = "First Steps to Freedom"
            else:
                response['message'] = "The door is locked tight. You'll need a key."
                response['type'] = "warning"
                response['sound'] = "door_locked.mp3"
        
        elif choice == "look_exits":
            response['message'] = "You feel along the walls but find nothing but cold, damp stone."
        
        return response
    
    def _handle_corridor_choice(self, choice):
        response = {'type': 'info', 'sound': None, 'achievement': None}
        
        if choice == "investigate_snoring":
            self.current_scene = "guard_room"
            response['message'] = "You carefully approach the source of the snoring and find a guard room."
            response['type'] = "info"
            
        elif choice == "move_quietly":
            if random.random() < 0.7:  # 70% chance of success
                self.current_scene = "treasure"
                response['message'] = "You move quietly down the corridor and discover a treasure room!"
                response['type'] = "success"
                if self.player.add_achievement("Silent Movement"):
                    response['achievement'] = "Silent Movement"
            else:
                self.player.take_damage(20)
                response['message'] = "You tripped over something noisy! The guards heard you and attacked."
                response['type'] = "danger"
                response['sound'] = "fight.mp3"
                if self.player.health <= 0:
                    self.game_over = True
                    self.outcome = "defeat"
                    self.outcome_description = "The guards overwhelmed you and you were thrown back into your cell."
        
        return response
    
    def _handle_guard_room_choice(self, choice):
        response = {'type': 'info', 'sound': None, 'achievement': None}
        
        if choice == "steal_keys":
            if random.random() < 0.5:  # 50% chance of success
                self.player.add_to_inventory("guard_key")
                response['message'] = "You successfully stole the keys without waking the guards!"
                response['type'] = "success"
                response['sound'] = "item_found.mp3"
                if self.player.add_achievement("Master Thief"):
                    response['achievement'] = "Master Thief"
            else:
                self.player.take_damage(30)
                response['message'] = "The guards woke up and attacked you!"
                response['type'] = "danger"
                response['sound'] = "fight.mp3"
                if self.player.health <= 0:
                    self.game_over = True
                    self.outcome = "defeat"
                    self.outcome_description = "The guards made sure you'll never try to escape again."
        
        elif choice == "attack_guards":
            if "small dagger" in self.player.inventory:
                if random.random() < 0.6:  # 60% chance of success with dagger
                    self.current_scene = "treasure"
                    response['message'] = "You defeated the guards! You find a key on them and proceed to the treasure room."
                    response['type'] = "success"
                    self.player.add_to_inventory("guard_key")
                    if self.player.add_achievement("Brute Force"):
                        response['achievement'] = "Brute Force"
                else:
                    self.player.take_damage(40)
                    response['message'] = "The guards overpowered you!"
                    response['type'] = "danger"
                    response['sound'] = "fight.mp3"
                    if self.player.health <= 0:
                        self.game_over = True
                        self.outcome = "defeat"
                        self.outcome_description = "The guards made sure you'll never try to escape again."
            else:
                response['message'] = "You don't have a weapon to attack!"
                response['type'] = "warning"
        
        elif choice == "back_out":
            self.current_scene = "corridor"
            response['message'] = "You quietly back out of the guard room."
            response['type'] = "info"
        
        return response
    
    def _handle_treasure_choice(self, choice):
        response = {'type': 'info', 'sound': None, 'achievement': None}
        
        if choice == "take_treasure":
            if "guard_key" in self.player.inventory:
                self.game_over = True
                self.outcome = "victory"
                self.outcome_description = "You escaped with treasure! You live to enjoy your spoils."
                response['message'] = "You take some treasure and use the key to escape!"
                response['type'] = "success"
                response['sound'] = "coins.mp3"
                if self.player.add_achievement("Treasure Hunter"):
                    response['achievement'] = "Treasure Hunter"
            else:
                response['message'] = "You can't leave yet - the exit door is locked!"
                response['type'] = "warning"
                response['sound'] = "door_locked.mp3"
        
        elif choice == "leave_clean":
            if "guard_key" in self.player.inventory:
                self.game_over = True
                self.outcome = "victory"
                self.outcome_description = "You escaped without taking anything. At least you're free."
                response['message'] = "You leave immediately, valuing your freedom over riches."
                response['type'] = "success"
                if self.player.add_achievement("Moral Victory"):
                    response['achievement'] = "Moral Victory"
            else:
                response['message'] = "You can't leave yet - the exit door is locked!"
                response['type'] = "warning"
                response['sound'] = "door_locked.mp3"
        
        elif choice == "search_potion":
            if random.random() < 0.4:  # 40% chance to find potion
                self.player.heal(30)
                response['message'] = "You found a healing potion! Your health increased."
                response['type'] = "success"
                response['sound'] = "item_found.mp3"
            else:
                response['message'] = "You searched but found no potions."
                response['type'] = "info"
        
        return response