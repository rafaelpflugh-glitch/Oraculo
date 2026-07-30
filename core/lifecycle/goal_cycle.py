class GoalCycle:

    def __init__(self):

        self.goals = []

    def update(self, goal):

        self.goals.append(goal)

    def report(self):

        return {

            "goals": self.goals

        }

    def reset(self):

        self.goals = []


goal_cycle = GoalCycle()