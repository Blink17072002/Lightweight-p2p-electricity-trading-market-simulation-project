from mesa import Agent

class ConsumerAgent(Agent):
    def __init__(self, unique_id, model, load_profile, node, alpha=0.2, shift_frac=0.2):
        super().__init__(unique_id, model)
        self.load_profile = load_profile
        self.node = node
        self.backlog = 0.0
        self.alpha = alpha          # price elasticity coefficient
        self.shift_frac = shift_frac  # fraction of demand to shift if expensive
        self.balance = 0.0

    def step(self):
        price = self.model.last_price or self.model.lmp[self.node]
        base = self.load_profile[self.model.hour] + self.backlog
        ref = self.model.lmp[self.node]
        # price elasticity: adjust demand
        demand = base * max(0, 1 - self.alpha * (price - ref) / ref)
        # load shifting: if price above ref, shift fraction
        if price > ref:
            shifted = self.shift_frac * demand
            demand -= shifted
            self.backlog = shifted
        else:
            # clear backlog when cheap
            demand += self.backlog
            self.backlog = 0.0
        # place bid
        bid_price = self.model.lmp[self.node]
        self.model.market.submit_bid(self, demand, bid_price)

class StorageAgent(Agent):
    def __init__(self, unique_id, model, node, capacity=50, soc=0.5):
        super().__init__(unique_id, model)
        self.node = node
        self.capacity = capacity
        self.soc = soc * capacity
        self.charge_rate = capacity * 0.2
        self.discharge_rate = capacity * 0.2
        self.balance = 0.0

    def step(self):
        price = self.model.last_price or self.model.lmp[self.node]
        # charge when cheap, discharge when expensive
        ref = self.model.lmp[self.node]
        if price < ref * 0.9 and self.soc < self.capacity:
            qty = min(self.charge_rate, self.capacity - self.soc)
            self.soc += qty
            self.model.market.submit_bid(self, qty, price)
        elif price > ref * 1.1 and self.soc > 0:
            qty = min(self.discharge_rate, self.soc)
            self.soc -= qty
            # submit as offer at price
            self.model.market.submit_offer(self, qty, price)
