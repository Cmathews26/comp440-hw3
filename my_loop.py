"""Your agent's loop, which you design in step 1a. The homework page says what the
loop is for, under "1a. Design the loop" (also in instructions/part1.md), and the
check tells you each rule it must follow when your loop breaks it.

You design the loop as an outline in plain words, in WRITEUP.md under 1a. The
loop below the line that says where it goes is Claude's translation of that
outline, written with the parts in loop_parts.py: each line of your outline is a
comment, with about one line of Python for it under it. To change the loop,
change your outline and ask Claude to translate it again.

Check it after each translation. The check uses a scripted stand-in for the
model and for Wikipedia, so it needs no key and costs nothing:

    uv run python check_loop.py

Part 0 runs the agent on the reference loop. Once every rule passes, the agent
runs on this loop and no other: the runs of 1c and later need it to pass.
"""

import anthropic

# Your loop does not need every name below. Some are for a loop that does more than the rules
# ask, and some are for Python you write yourself, without the parts.
from agent import (ACCEPTED, DECLINED, INSTRUCTIONS, MAX_REJECTED, MAX_STEPS, MODEL, NO_ANSWER,
                   OUT_OF_STEPS, RAN_OUT, REJECTED, REJECTED_TOO_OFTEN, REMINDED, REMINDER,
                   TOOLS, answer_problem, clean_answer, finish, run_tool)
from loop_parts import Conversation


def run_agent(claim, client=None, max_steps=MAX_STEPS, lookup=run_tool):
    """Check one claim. Returns what talk.accept() or talk.stop() returns."""
    client = client or anthropic.Anthropic()
    system = INSTRUCTIONS.read_text()
    messages = [{"role": "user", "content": f"Claim: {claim}"}]
    trace, read_so_far = [], []
    talk = Conversation(claim, client, system, messages, trace, read_so_far, lookup)
    steps = 0          # lookups made so far
    rejected = 0       # answers sent back so far

    # Your loop should repeatedly call the model with the message history so far, and ask for
    # its next reply. It should check whether the model has given an answer yet. If not, it should
    # make the lookups that reply asks for, and add what they return to the history. It should
    # also pay attention to whether the loop has reached its limit: a claim that runs out of
    # lookups cannot be decided.
    # ---- your loop goes below this line (step 1a) ----

    while True:
        # Ask the model for a reply
        reply = talk.ask()
        # and perform its requested lookups individually, saving each result and increasing the
        # counter after each lookup.
        for call in reply.lookups:
            # If the requested lookups exceed the remaining allowance, perform only those within
            # the limit and report the skipped lookups.
            #   (placed here, inside the lookups, because it says which of them are performed)
            if steps >= max_steps:
                talk.give(call, OUT_OF_STEPS.format(n=max_steps))
                continue
            result = talk.run(call)
            talk.give(call, result)
            steps += 1

        # Send all results together before asking the model again.
        talk.send_results()

        # If the reply also contains an answer, return it after processing the lookups and stop.
        if reply.answer is not None:
            return talk.accept(reply.answer, steps)

        # Once the limit is reached without an answer, ask the model one final time using the
        # information collected.
        if steps >= max_steps:
            reply = talk.ask()
            # If it provides an answer, return it and stop.
            if reply.answer is not None:
                return talk.accept(reply.answer, steps)
            # If it requests additional lookups instead, stop with no verdict.
            if reply.lookups:
                return talk.stop(RAN_OUT, steps)
