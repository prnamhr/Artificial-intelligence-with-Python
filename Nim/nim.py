import math
import random
import time


class Nim():

    # Initialize the game with the given starting piles
    def __init__(self, initial=[1, 3, 5, 7]):
        """
        Initialize game board.
        Each game board has
            - `piles`: a list of how many elements remain in each pile
            - `player`: 0 or 1 to indicate which player's turn
            - `winner`: None, 0, or 1 to indicate who the winner is
        """
        # Copy the initial piles to avoid unintended modifications
        self.piles = initial.copy()
        # Set the starting player to player 0
        self.player = 0
        # Initially, there is no winner
        self.winner = None

    # Method to calculate available actions given the current piles
    @classmethod
    def available_actions(cls, piles):
        """
        Nim.available_actions(piles) takes a `piles` list as input
        and returns all of the available actions `(i, j)` in that state.

        Action `(i, j)` represents the action of removing `j` items
        from pile `i` (where piles are 0-indexed).
        """
        # Initialize a set to store all possible actions
        actions = set()
        # Iterate over each pile and its size
        for i, pile in enumerate(piles):
            # Iterate over the possible number of items to remove
            for j in range(1, pile + 1):
                # Add the action (pile index, count) to the set
                actions.add((i, j))
        # Return all valid actions
        return actions

    # Method to identify the opponent of the current player
    @classmethod
    def other_player(cls, player):
        """
        Nim.other_player(player) returns the player that is not
        `player`. Assumes `player` is either 0 or 1.
        """
        # If the current player is 1, return 0, and vice versa
        return 0 if player == 1 else 1

    # Method to switch to the other player's turn
    def switch_player(self):
        """
        Switch the current player to the other player.
        """
        # Update the current player to the opponent
        self.player = Nim.other_player(self.player)

    # Method to execute a move in the game
    def move(self, action):
        """
        Make the move `action` for the current player.
        `action` must be a tuple `(i, j)`.
        """
        # Extract the pile index and the number of items to remove
        pile, count = action

        # Check if the game has already been won
        if self.winner is not None:
            raise Exception("Game already won")
        # Validate the pile index
        elif pile < 0 or pile >= len(self.piles):
            raise Exception("Invalid pile")
        # Validate the number of items to remove
        elif count < 1 or count > self.piles[pile]:
            raise Exception("Invalid number of objects")

        # Update the pile by removing the specified number of items
        self.piles[pile] -= count
        # Switch to the other player's turn
        self.switch_player()

        # Check if all piles are empty
        if all(pile == 0 for pile in self.piles):
            # Declare the other player as the winner
            self.winner = self.player

# Define the AI class for playing Nim using Q-learning


class NimAI():

    # Initialize the AI with learning and exploration rates
    def __init__(self, alpha=0.5, epsilon=0.1):
        """
        Initialize AI with an empty Q-learning dictionary,
        an alpha (learning) rate, and an epsilon rate.

        The Q-learning dictionary maps `(state, action)`
        pairs to a Q-value (a number).
         - `state` is a tuple of remaining piles, e.g. (1, 1, 4, 4)
         - `action` is a tuple `(i, j)` for an action
        """
        # Dictionary to store Q-values for state-action pairs
        self.q = dict()
        # Learning rate for updating Q-values
        self.alpha = alpha
        # Exploration rate for epsilon-greedy strategy
        self.epsilon = epsilon

    # Method to update the Q-learning model
    def update(self, old_state, action, new_state, reward):
        """
        Update Q-learning model, given an old state, an action taken
        in that state, a new resulting state, and the reward received
        from taking that action.
        """
        # Get the current Q-value for the given state-action pair
        old = self.get_q_value(old_state, action)
        # Determine the best future reward based on the new state
        best_future = self.best_future_reward(new_state)
        # Update the Q-value using the Q-learning formula
        self.update_q_value(old_state, action, old, reward, best_future)

    # Method to retrieve the Q-value for a given state and action
    def get_q_value(self, state, action):
        """
        Return the Q-value for the state `state` and the action `action`.
        If no Q-value exists yet in `self.q`, return 0.
        """
        # Return the Q-value or 0 if the pair is not in the dictionary
        return self.q.get((tuple(state), action), 0)

    # Method to update the Q-value for a state-action pair
    def update_q_value(self, state, action, old_q, reward, future_rewards):
        """
        Update the Q-value for the state `state` and the action `action`
        given the previous Q-value `old_q`, a current reward `reward`,
        and an estimate of future rewards `future_rewards`.

        Use the formula:

        Q(s, a) <- old value estimate
                   + alpha * (new value estimate - old value estimate)
        """
        # Compute the updated Q-value using the Q-learning formula
        self.q[(tuple(state), action)] = old_q + self.alpha * (
            (reward + future_rewards) - old_q
        )

    # Method to find the best possible future reward
    def best_future_reward(self, state):
        """
        Given a state `state`, consider all possible `(state, action)`
        pairs available in that state and return the maximum of all
        of their Q-values.
        """
        # Get all available actions for the given state
        actions = Nim.available_actions(state)
        # If no actions are available, return 0
        if not actions:
            return 0
        # Return the maximum Q-value among all actions
        return max(self.q.get((tuple(state), action), 0) for action in actions)

    # Method to choose an action based on the current state
    def choose_action(self, state, epsilon=True):
        """
        Given a state `state`, return an action `(i, j)` to take.

        Use epsilon-greedy strategy if `epsilon` is True.
        """
        # Get all possible actions for the current state
        actions = list(Nim.available_actions(state))
        # If no actions are available, return None
        if not actions:
            return None
        # Choose a random action with probability epsilon
        if epsilon and random.random() < self.epsilon:
            return random.choice(actions)
        # Otherwise, choose the action with the highest Q-value
        best_action = max(actions, key=lambda action: self.q.get((tuple(state), action), 0))
        return best_action

# Function to train the AI by playing against itself


def train(n):
    """
    Train an AI by playing `n` games against itself.
    """
    # Initialize a new NimAI instance
    player = NimAI()
    # Train for n games
    for i in range(n):
        # Create a new game instance
        game = Nim()
        # Track the last states and actions for both players
        last = {0: {"state": None, "action": None}, 1: {"state": None, "action": None}}
        # Play the game
        while True:
            state = game.piles.copy()
            action = player.choose_action(state)
            last[game.player]["state"] = state
            last[game.player]["action"] = action
            game.move(action)
            new_state = game.piles.copy()
            if game.winner is not None:
                player.update(state, action, new_state, -1)
                player.update(last[game.player]["state"], last[game.player]["action"], new_state, 1)
                break
            elif last[game.player]["state"] is not None:
                player.update(last[game.player]["state"], last[game.player]["action"], new_state, 0)
    return player

# Function to play a game against a trained AI


def play(ai, human_player=None):
    """
    Play human game against the AI.
    """
    # Randomize who starts if not specified
    if human_player is None:
        human_player = random.randint(0, 1)
    # Create a new game instance
    game = Nim()
    while True:
        # Display the piles
        print("Piles:")
        for i, pile in enumerate(game.piles):
            print(f"Pile {i}: {pile}")
        # Human player's turn
        if game.player == human_player:
            print("Your Turn")
            while True:
                pile = int(input("Choose Pile: "))
                count = int(input("Choose Count: "))
                if (pile, count) in Nim.available_actions(game.piles):
                    break
                print("Invalid move, try again.")
        else:
            # AI's turn
            pile, count = ai.choose_action(game.piles, epsilon=False)
            print(f"AI chose to take {count} from pile {pile}.")
        game.move((pile, count))
        if game.winner is not None:
            winner = "Human" if game.winner == human_player else "AI"
            print(f"Winner is {winner}")
            return
