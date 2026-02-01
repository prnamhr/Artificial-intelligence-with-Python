import sys
from collections import deque

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)

        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())

    def enforce_node_consistency(self):
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """
        for variable in self.crossword.variables:
            # We need to iterate over a copy of the domain since we will modify the set
            for domain in set(self.domains[variable]):
                if variable.length != len(domain):
                    # Remove word if it does not satisfy the length constraint
                    self.domains[variable].remove(domain)

    def revise(self, x, y):
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        revised = False
        overlap = self.crossword.overlaps.get((x, y))
        
        if overlap:
            i, j = overlap
            # Make a copy since we'll be modifying domain during iteration
            for word_x in set(self.domains[x]):
                # Check if there exists a word_y that satisfies the overlap constraint
                if not any(word_x[i] == word_y[j] for word_y in self.domains[y]):
                    self.domains[x].remove(word_x)
                    revised = True
        
        return revised

    def ac3(self, arcs=None):
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        queue = deque(arcs if arcs is not None else [
            (x, y) for x in self.crossword.variables for y in self.crossword.neighbors(x)
        ])

        while queue:
            x, y = queue.popleft()
            # Apply revise and check if any revisions are made
            if self.revise(x, y):
                # If domain of x is empty after revision, return False
                if not self.domains[x]:
                    return False
                # Add arcs (z, x) to the queue for each neighbor z of x (except y)
                for z in self.crossword.neighbors(x) - {y}:
                    queue.append((z, x))
        return True

    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        for variable in self.crossword.variables:
            if variable not in assignment or assignment[variable] is None:
                return False

        return True

    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        assigned_words = set()
        for variable, word in assignment.items():
            if word in assigned_words:
                return False  # Duplicate word found
            assigned_words.add(word)

            # Check if the word length matches the variable's length
            if len(word) != variable.length:
                return False

            for neighbor in self.crossword.neighbors(variable):
                if neighbor in assignment:
                    overlap = self.crossword.overlaps[variable, neighbor]
                    if overlap:
                        i, j = overlap
                        if word[i] != assignment[neighbor][j]:
                            return False  # Conflict in character values
        return True  # All checks passed

    def order_domain_values(self, var, assignment):
        """
        Return a list of values in the domain of `var`, in order by
        least-constraining value heuristic - values that rule out the fewest
        choices for neighboring variables are considered first.
        """
        def count_eliminations(value):
            """Count how many values would be eliminated for neighboring variables."""
            count = 0
            for neighbor in self.crossword.neighbors(var):
                if neighbor not in assignment:  # Only consider unassigned neighbors
                    overlap = self.crossword.overlaps[var, neighbor]
                    if overlap:  # If there is an overlap
                        i, j = overlap
                        # Check how many values would be eliminated from neighbor's domain
                        for neighbor_value in self.domains[neighbor]:
                            if value[i] != neighbor_value[j]:  # Count values that would be eliminated
                                count += 1
            return count

        return sorted(self.domains[var], key=count_eliminations)

    def select_unassigned_variable(self, assignment):
        """
        Return an unassigned variable, selected according to the minimum remaining value
        and degree heuristics.
        """
        unassigned_vars = [v for v in self.crossword.variables if v not in assignment]
        if not unassigned_vars:
            return None
        
        # Return variable with minimum remaining values and maximum degree
        return min(
            unassigned_vars,
            key=lambda v: (
                len(self.domains[v]),  # First key: minimum remaining values
                -len(self.crossword.neighbors(v))  # Second key: maximum degree (using negative)
            )
        )

    def backtrack(self, assignment):
        """
        Use backtracking search to find a complete satisfactory assignment.
        """
        # Check if assignment is complete
        if self.assignment_complete(assignment):
            return assignment  # Found a complete assignment

        # Select an unassigned variable
        var = self.select_unassigned_variable(assignment)

        # Order the domain values for the selected variable
        for value in self.order_domain_values(var, assignment):
            # Assign the value to the variable
            assignment[var] = value

            # Check for consistency
            if self.consistent(assignment):
                # Perform arc consistency (optional but can improve efficiency)
                # arcs can be None, or you can create a list of arcs for this var
                if self.ac3(arcs=None):
                    result = self.backtrack(assignment)  # Recursive call
                    if result is not None:
                        return result  # Found a valid assignment

            # If we reach here, it means we need to backtrack
            del assignment[var]  # Remove the variable assignment

        return None  # No valid assignment found
    

def main():
    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
