class Player:
    def __init__(self):
        self.inventory = []
        self.health = 100
        self.max_health = 100
        self.achievements = []
    
    def add_achievement(self, name):
        if name not in self.achievements:
            self.achievements.append(name)
            return True
        return False
    
    def add_to_inventory(self, item):
        if item not in self.inventory:
            self.inventory.append(item)
            return True
        return False
    
    def take_damage(self, amount):
        self.health = max(0, self.health - amount)
        return self.health > 0
    
    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)
        return self.health