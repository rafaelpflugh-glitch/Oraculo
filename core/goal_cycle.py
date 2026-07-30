# core/lifecycle/goal_cycle.py


class GoalCycle:

    def __init__(self):

        self.goals = []

    def report(self):

        return self.goals


goal_cycle = GoalCycle()