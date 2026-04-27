import simpy
import random
import statistics

wait_times = []


class Theater(object):
    def __init__(self, env, num_cashiers, num_servers, num_ushers):
        self.env = env
        self.cashier = simpy.Resource(env, num_cashiers)  # sells tickets
        self.server  = simpy.Resource(env, num_servers)   # sells food
        self.usher   = simpy.Resource(env, num_ushers)    # checks tickets at the door

    # Each step below simulates how long that task takes (in minutes)

    def purchase_ticket(self, moviegoer):
        yield self.env.timeout(random.randint(1, 3))      # 1–3 min to buy a ticket

    def check_ticket(self, moviegoer):
        yield self.env.timeout(3 / 60)                    # very quick — just a few seconds

    def sell_food(self, moviegoer):
        yield self.env.timeout(random.randint(1, 6))      # 1–6 min to order food


# -----------------------------------------------------------
# MOVIEGOER PROCESS
# Each person goes: arrive → buy ticket → check ticket → (maybe) buy food → done
# -----------------------------------------------------------
def go_to_movies(env, moviegoer, theater):
    arrival_time = env.now

    # Step 1: Buy a ticket at the cashier
    with theater.cashier.request() as request:
        yield request
        yield env.process(theater.purchase_ticket(moviegoer))

    # Step 2: Get ticket checked by usher at the door
    with theater.usher.request() as request:
        yield request
        yield env.process(theater.check_ticket(moviegoer))

    # Step 3: 50% chance the moviegoer wants to buy food
    if random.choice([True, False]):
        with theater.server.request() as request:
            yield request
            yield env.process(theater.sell_food(moviegoer))

    # Total time from arrival to being seated
    wait_times.append(env.now - arrival_time)


# -----------------------------------------------------------
# MOVIEGOER GENERATOR
# Sends a new moviegoer into the theater every 0.20 minutes (about every 12 seconds)
# -----------------------------------------------------------
def run_theater(env, num_cashiers, num_servers, num_ushers):
    theater = Theater(env, num_cashiers, num_servers, num_ushers)

    # Start with a few people already arriving
    for moviegoer in range(3):
        env.process(go_to_movies(env, moviegoer, theater))

    # Keep generating new moviegoers until the sim ends
    moviegoer = 3
    while True:
        yield env.timeout(0.20)  # new person arrives every ~12 seconds
        env.process(go_to_movies(env, moviegoer, theater))
        moviegoer += 1


# -----------------------------------------------------------
# HELPER — asks user for input and makes sure it's a valid number
# -----------------------------------------------------------
def get_user_input():
    num_cashiers = int(input("How many cashiers are working? "))
    num_servers  = int(input("How many food servers are working? "))
    num_ushers   = int(input("How many ushers are working? "))
    return num_cashiers, num_servers, num_ushers


# -----------------------------------------------------------
# MAIN
# -----------------------------------------------------------
def main():
    random.seed(42)
    num_cashiers, num_servers, num_ushers = get_user_input()

    # Set up and run the simulation for 90 minutes (a typical pre-show window)
    env = simpy.Environment()
    env.process(run_theater(env, num_cashiers, num_servers, num_ushers))
    env.run(until=90)

    # Results
    avg_wait = statistics.mean(wait_times)
    print(f"\nRunning simulation with {num_cashiers} cashier(s), "
          f"{num_servers} server(s), {num_ushers} usher(s)...")
    print(f"The average wait time is {round(avg_wait, 2)} minutes.")


if __name__ == "__main__":
    main()