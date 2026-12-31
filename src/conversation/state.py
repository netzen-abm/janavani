"""Process-local Telegram conversation-step state.

A service restart clears these step markers. The encrypted webhook inbox can
re-deliver pending updates, but it does not restore a user's previous step or
short-lived draft buffer; the user may need to restart the interaction.
No message text or citizen narrative belongs in this mapping.
"""

user_states = {}


def set_state(user_id, state):
    user_states[user_id] = state


def get_state(user_id):
    return user_states.get(user_id, "NEW")