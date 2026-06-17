# Example Apex Script
# Attach this to a GameObject to make it rotate and move

def start():
    Debug.log("Script started on " + game_object.name)

def update():
    # Rotate the object around Y axis
    speed = 45.0  # degrees per second
    transform.rotation[1] += speed * Time.delta_time

    # Move with WASD keys
    move_speed = 3.0
    if Input.get_key('w'):
        transform.position[2] -= move_speed * Time.delta_time
    if Input.get_key('s'):
        transform.position[2] += move_speed * Time.delta_time
    if Input.get_key('a'):
        transform.position[0] -= move_speed * Time.delta_time
    if Input.get_key('d'):
        transform.position[0] += move_speed * Time.delta_time

    # Jump with space
    if Input.get_key('space'):
        transform.position[1] += move_speed * Time.delta_time
