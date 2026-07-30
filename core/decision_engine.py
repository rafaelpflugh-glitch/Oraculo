_decision_log = []

def get_decision_log():
    return _decision_log

def add_decision(entry):
    _decision_log.append(entry)
    return _decision_log
