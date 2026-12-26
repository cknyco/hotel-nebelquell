"""The balance of the whole game: how loud each sound is meant to be, and how many versions of it exist.

Loudness is in LUFS as the player hears it, after `gain`: integrated for loops, the loudest 400 ms for one-shots.
"""

import foley_tea

MUSIC = {
    'mus_title': -21, 'mus_hall': -26, 'mus_safe': -23, 'mus_dread': -26, 'mus_depths': -26, 'mus_spring': -24,
    'mus_station': -25, 'mus_chase': -18, 'mus_finale': -18, 'mus_ring': -20, 'mus_rescued': -21, 'mus_late': -21,
         'mus_dead': -24,
    # The Night of the Masks
    'mus_upstairs': -27, 'mus_ours': -23, 'mus_ball': -23, 'mus_chapel': -27, 'mus_guilty': -18, 'mus_peace': -21, 'mus_midnight': -20,
    'mus_guests': -18, 'mus_terrace': -23,
}
ONCE = {'mus_terrace', 'amb_train'}                         # they end; the browser plays them once

# Heard instead of a room's music once the case is solved, see music_dawn.py
ASLEEP = {'mus_asleep': -25, 'mus_homeward': -20}

AMBIENCE = {
    'amb_hall': -35, 'amb_small': -38, 'amb_kitchen': -36, 'amb_wind': -33, 'amb_fire': -37, 'amb_water': -35,
            'amb_boiler': -32,
    'amb_cave': -34, 'amb_station': -31,
    'amb_corridor': -36, 'amb_ballroom': -35, 'amb_chapel': -36, 'amb_tower': -30, 'amb_laundry': -34, 'amb_cellar': -34, 'amb_train': -28,
}

# name: (loudness, versions)
ONE_SHOTS = {
    'ui_move': (-31, 1), 'ui_select': (-28, 1), 'ui_back': (-29, 1), 'ui_error': (-27, 1),
    'note_open': (-27, 2), 'item_pickup': (-25, 1), 'key_pickup': (-23, 1),
    'door_wood': (-22, 2), 'door_metal': (-20, 2), 'door_locked': (-23, 2), 'door_unlock': (-25, 1),
             'door_bolt': (-21, 1), 'door_crust': (-21, 1),
    'step_stone': (-30, 6), 'step_wood': (-29, 6), 'step_carpet': (-34, 6), 'step_tile': (-30, 6), 'step_metal': (-28, 6),
    'step_steeped': (-30, 5),
    'pistol_shot': (-14, 3), 'shotgun_shot': (-11, 2), 'flare_shot': (-15, 1), 'knife_swing': (-26, 3),
             'dry_fire': (-28, 1),
    'pistol_reload': (-25, 1), 'shotgun_reload': (-24, 1), 'flare_reload': (-25, 1),
    'hit_crust': (-20, 4), 'hit_knife': (-21, 3),
    'jhon_hurt': (-20, 3), 'jhon_grabbed': (-21, 3), 'jhon_die': (-21, 1), 'heal_bandage': (-27, 1),
             'heal_tonic': (-26, 1),
    'steeped_moan': (-24, 5), 'steeped_alert': (-21, 3), 'steeped_lunge': (-18, 3), 'steeped_bite': (-19, 2),
             'steeped_hurt': (-20, 4),
    'steeped_fall': (-20, 2), 'steeped_rise': (-22, 2),
    'glocke_toll': (-12, 3), 'glocke_step': (-20, 4), 'glocke_swing': (-19, 2), 'glocke_hit': (-18, 4),
             'glocke_stunned': (-15, 1),
    'glocke_recover': (-17, 1), 'glocke_door': (-15, 1),
    'phone_ring': (-21, 1), 'phone_pickup': (-25, 1), 'radio_save': (-24, 1), 'trunk_open': (-24, 1),
             'freezer_open': (-23, 1),
    'pump_start': (-19, 1), 'barometer_turn': (-28, 3), 'valve_turn': (-24, 3),
    'bell_lark': (-19, 1), 'bell_blackbird': (-19, 1), 'bell_stag': (-19, 1), 'bell_ox': (-18, 1),
    'puzzle_wrong': (-23, 1), 'puzzle_solved': (-21, 1), 'pool_drain': (-17, 1), 'crust_break': (-21, 1),
    'car_power': (-18, 1), 'car_ready': (-18, 1), 'car_depart': (-16, 1),
    # The Night of the Masks
    'lift_ride': (-20, 1), 'doorman_bow': (-21, 1), 'safe_dial': (-28, 3), 'safe_open': (-20, 1), 'pipes_who': (-28, 3),
    'slip_open': (-26, 2), 'notebook_open': (-28, 2), 'notebook_write': (-29, 3), 'notebook_strike': (-28, 3), 'notebook_glow': (-23, 1),
    'ring_turn': (-25, 3), 'ring_lock': (-21, 1), 'clock_wrong': (-14, 1), 'clock_right': (-16, 1), 'all_rest': (-21, 1),
    'mask_alert': (-21, 3), 'mask_lunge': (-18, 3), 'mask_hurt': (-20, 3), 'mask_fall': (-20, 1), 'step_mask': (-29, 6),
    'glocke_takes': (-17, 1), 'glocke_hum': (-21, 1), 'bell_down': (-18, 1), 'pen_write': (-26, 1), 'lights_on': (-18, 1),
} | foley_tea.ONE_SHOTS
