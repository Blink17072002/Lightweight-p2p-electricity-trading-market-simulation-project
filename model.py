from mesa import Model
from mesa.time import BaseScheduler
import random
from agents import ConsumerAgent, StorageAgent

class Market:
    def __init__(self):
        self.bids = []
        self.offers = []
        self.history = []

    def submit_bid(self, agent, qty, price):
        self.bids.append((agent, qty, price, 'buy'))

    def submit_offer(self, agent, qty, price):
        self.offers.append((agent, qty, price, 'sell'))

    def clear(self):
        trades = []

        # fallback: if no offers, grid sells to all buyers
        if self.bids and not self.offers:
            for buyer, qty, price, _ in self.bids:
                # grid acts as seller
                trades.append((buyer, None, qty, price))
            self.bids.clear()
            return trades

        # double auction: match bids and offers
        self.bids.sort(key=lambda x: x[2], reverse=True)
        self.offers.sort(key=lambda x: x[2])
        bi, oi = 0, 0
        while bi < len(self.bids) and oi < len(self.offers):
            b_agent, b_qty, b_price, _ = self.bids[bi]
            o_agent, o_qty, o_price, _ = self.offers[oi]
            if b_price >= o_price:
                trade_qty = min(b_qty, o_qty)
                trade_price = (b_price + o_price) / 2
                trades.append((b_agent, o_agent, trade_qty, trade_price))
                # update remaining quantities
                self.bids[bi] = (b_agent, b_qty - trade_qty, b_price, 'buy')
                self.offers[oi] = (o_agent, o_qty - trade_qty, o_price, 'sell')
                if self.bids[bi][1] == 0:
                    bi += 1
                if self.offers[oi][1] == 0:
                    oi += 1
            else:
                break

        # clear order books
        self.bids.clear()
        self.offers.clear()
        return trades

class MarketModel(Model):
    def __init__(self, N, storage_fraction, load_profiles, lmp_dict):
        super().__init__()
        self.schedule = BaseScheduler(self)
        self.market = Market()
        self.hour = 0
        self.last_price = None
        self.lmp = lmp_dict
        nodes = list(lmp_dict.keys())
        # create consumer agents
        for i in range(N):
            node = random.choice(nodes)
            self.schedule.add(ConsumerAgent(i, self, load_profiles[i], node))
        # create storage agents
        for j, node in enumerate(random.choices(nodes, k=int(N * storage_fraction))):
            self.schedule.add(StorageAgent(N + j, self, node))

    def step(self):
        # clear previous orders
        self.market.bids.clear()
        self.market.offers.clear()
        # agents submit bids/offers
        self.schedule.step()
        # clear market and record trades
        trades = self.market.clear()
        if trades:
            prices = []
            for buyer, seller, qty, price in trades:
                # buyer pays
                buyer.balance -= qty * price
                # seller receives or grid fallback
                if seller:
                    seller.balance += qty * price

                # record % buyer agent, seller id or 'grid'
                self.market.history.append({
                    'buyer': buyer.unique_id,
                    'seller': seller.unique_id if seller else 'grid',
                    'node': getattr(buyer, 'node', getattr(seller, 'node', None)),
                    'hour': self.hour,
                    'qty': qty,
                    'price': price
                })
                prices.append(price)
            self.last_price = sum(prices) / len(prices)

        # advance clock
        self.hour = (self.hour + 1) % 24
        self.last_price = None