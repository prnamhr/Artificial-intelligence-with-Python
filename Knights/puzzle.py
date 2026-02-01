from logic import *

# Define symbols for characters A, B, and C as either Knight or Knave
# A is either a Knight or a Knave
AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")

# B is either a Knight or a Knave
BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")

# C is either a Knight or a Knave
CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Puzzle 0
# A says "I am both a knight and a knave."
# Define knowledge base for Puzzle 0
knowledge0 = And(
    # A is either a Knight or a Knave
    Or(AKnight, AKnave),
    # If A is a Knight, then the statement is true
    Implication(AKnight, And(AKnight, AKnave)),
    # If A is a Knave, then the statement is false
    Implication(AKnave, Not(And(AKnight, AKnave)))
)

# Puzzle 1
# A says "We are both knaves."
# B says nothing.
# Define knowledge base for Puzzle 1
knowledge1 = And(
    # A is either a Knight or a Knave
    Or(AKnight, AKnave),
    # B is either a Knight or a Knave
    Or(BKnight, BKnave),
    # If A is a Knight, then the statement is true
    Implication(AKnight, And(AKnave, BKnave)),
    # If A is a Knave, then the statement is false
    Implication(AKnave, Not(And(AKnave, BKnave)))
)

# Puzzle 2
# A says "We are the same kind."
# B says "We are of different kinds."
# Define knowledge base for Puzzle 2
knowledge2 = And(
    # A is either a Knight or a Knave
    Or(AKnight, AKnave),
    # B is either a Knight or a Knave
    Or(BKnight, BKnave),
    # If A is a Knight, then the statement is true
    Implication(AKnight, Or(And(AKnight, BKnight), And(AKnave, BKnave))),
    # If A is a Knave, then the statement is false
    Implication(AKnave, Not(Or(And(AKnight, BKnight), And(AKnave, BKnave)))),
    # If B is a Knight, then the statement is true
    Implication(BKnight, Or(And(AKnight, BKnave), And(AKnave, BKnight))),
    # If B is a Knave, then the statement is false
    Implication(BKnave, Not(Or(And(AKnight, BKnave), And(AKnave, BKnight))))
)

# Puzzle 3
# A says either "I am a knight." or "I am a knave.", but you don't know which.
# B says "A said 'I am a knave'."
# B says "C is a knave."
# C says "A is a knight."
# Define knowledge base for Puzzle 3
knowledge3 = And(
    # A is either a Knight or a Knave
    Or(AKnight, AKnave),
    # B is either a Knight or a Knave
    Or(BKnight, BKnave),
    # C is either a Knight or a Knave
    Or(CKnight, CKnave),
    # If A is a Knight, then one of the statements is true
    Implication(AKnight, Or(AKnight, AKnave)),
    # If A is a Knave, then one of the statements is false
    Implication(AKnave, Not(Or(AKnight, AKnave))),
    # If B is a Knight, then the statements about A and C are true
    Implication(BKnight, Or(AKnave, CKnave)),
    # If B is a Knave, then the statements about A and C are false
    Implication(BKnave, Not(Or(AKnave, CKnave))),
    # If C is a Knight, then A is a Knight
    Implication(CKnight, AKnight),
    # If C is a Knave, then A is not a Knight
    Implication(CKnave, Not(AKnight))
)


# Define main function to solve the puzzles
def main():
    # List of symbols representing characters A, B, and C
    symbols = [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]
    # List of puzzles with their corresponding knowledge bases
    puzzles = [
        ("Puzzle 0", knowledge0),
        ("Puzzle 1", knowledge1),
        ("Puzzle 2", knowledge2),
        ("Puzzle 3", knowledge3)
    ]
    # Iterate through each puzzle
    for puzzle, knowledge in puzzles:
        print(puzzle)
        # Check if the knowledge base is empty
        if len(knowledge.conjuncts) == 0:
            print("    Not yet implemented.")
        else:
            # Iterate through each symbol
            for symbol in symbols:
                # Check if the symbol satisfies the knowledge base
                if model_check(knowledge, symbol):
                    print(f"    {symbol}")


# Execute main function if the script is run directly
if __name__ == "__main__":
    main()
