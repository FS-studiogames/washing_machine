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
# step_time(step): say how many seconds each step lasts. "wash" takes 6, "rinse" 4 and "spin" 3.

# next_step(step): a step just finished, so say which one comes next. After "wash" comes "rinse", after "rinse" comes "spin", and after "spin" comes "done".

# drum_speed(step): say how fast the drum turns. "wash" is 2, "rinse" 4, "spin" 10 and "done" 0.

# door_locked(step): say True while the machine is working, and False only when the step is "done". If you open the door too early, water splashes on the floor.