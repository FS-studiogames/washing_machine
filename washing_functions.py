def next_step(step):
    if step == "wash":
        return "rinse"
    if step == "rinse":
        return "spin"
    return "done"        


def step_time(step):
    if step == "wash":
        return 6

    if step == "rinse":
        return 4

    if step == "spin":
        return 3   


def drum_speed(step):
    if step == "wash":
        return 2
    if step == "rinse":
        return 4
    if step == "spin":
        return 10
    return 0

def door_locked(step):
    if step == "done":
        return False

    return True    
