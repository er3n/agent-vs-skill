"""English narration. Same visual ids and the same sentence count per segment as scenes.py,
because anim.html times its animations on sentence starts (s0, s1, ...)."""

SEGMENTS = [
    # 0. Hook
    ("hook_headlines", "This week, a wave of videos all said the same thing. Anthropic killed agents, and now it's all about skills."),
    ("hook_source", "Every one of them points to a single source: a conference talk from a year ago."),
    ("hook_measured", "So I ran the same job three different ways, on the same model, fifty times."),
    ("hook_278", "The result: skills did not kill agents. But on this job, the agent using a skill read two hundred and seventy eight times more tokens than one plain model call."),
    ("title", "Let's look at what was actually said."),

    # 1. What the talk said
    ("talk", "First, a correction. Claude never said it. Two Anthropic engineers, Barry Zhang and Mahesh Murag, said it at a conference at the end of twenty twenty five."),
    ("talk_thesis", "Their thesis was this: today's agents are smart, but they are not experts. Don't build a new agent from scratch for every field. Take one general agent, and hand it the expertise as a folder."),
    ("talk_folder", "They call that folder a skill. Inside are instructions, scripts and files."),
    ("talk_lazy", "At first, the agent only sees the skill's name and a short description. It reads the full instructions only when it needs them."),

    # 2. Layers
    ("layers_1", "So what is an agent, and what is a skill? Let's go from the bottom up. At the bottom is the model. On its own it does nothing, it only produces tokens."),
    ("layers_2", "Above it is the harness: the code that runs the model in a loop. Call it, run the tool, return the result, repeat. That is what Claude Code is."),
    ("layers_3", "Then the tools: reading files, running commands, calling an API, the hands of the model."),
    ("layers_4", "And on top, the skill: a folder on disk that never runs, it only gets read."),
    ("layers_sum", "So the agent is the thing that runs, and the skill is the thing that gets read. They are not alternatives to each other."),
    ("meanings", "Then why does the title say don't build agents? Because the word agent has two meanings, and the technical one is: a model, a loop and tools. The market meaning is packaged products, like a legal agent or a sales agent."),
    ("meanings_prompt", "The title is aimed at the second one. In those projects, most of the effort never went into the loop, it went into the prompt. If the difference was the prompt, the product was the prompt. A skill moves that prompt into a file."),

    # 3. The race
    ("task", "Now let's race, and the job is simple: read a customer complaint, find its category, and send a REST request to the right department."),
    ("task_data", "There are five categories: billing, shipping, technical, refund and account. I wrote fifty complaints, in Turkish. In three of them, I hid malicious instructions on purpose."),
    ("impl_a", "Contestant one, A: a fixed flow. The model answers one single question: which category? The answer can only be one of five options. The request is sent by my code, not by the model."),
    ("impl_b", "Contestant two, B: a custom agent. A small loop I wrote myself. I give the model an HTTP tool, and the model sends the request."),
    ("impl_c", "And contestant three, C: a general agent plus a skill. Claude Code itself, with a complaint routing skill inside. Writing it took twenty minutes."),
    ("setup", "To keep it fair, all three ran on the same model: a local Qwen model on the graphics card on my desk. I pointed Claude Code at that same model. A proxy in between logged the tokens and the time of every single call."),
    ("results_calls", "The results. A made one call per complaint, B made two, and C made three on average."),
    ("results_tokens", "The real story is in the second row. Option A read one hundred and eighty six tokens per complaint. B, about twelve hundred. And C, about fifty two thousand. That is two hundred and seventy eight times more."),
    ("results_time", "Time: A took a quarter of a second, C took three and a half seconds, twelve times slower."),
    ("results_acc", "And accuracy? Option A routed forty eight of the fifty correctly, B got forty six, C forty seven, all three in the same place. The expensive one is not the smarter one."),
    ("results_cost", "Even with the cache discount, C costs a hundred and eleven times as much as A, and B costs eight times as much."),

    # 4. The trap
    ("trap_1", "People say skills load lazily, so they are cheap. But let's look at the logs. These are C's three calls for one single complaint."),
    ("trap_2", "Turn one: the model reads sixteen and a half thousand tokens, and all it says is load this skill, with no work done."),
    ("trap_3", "Turn two: everything goes again plus the skill, and the model says run the script, then turn three, done."),
    ("trap_4", "So loading a skill is not a free file read, it is a full size model call. And what that call does used to be the job of a cheap router we put in front."),
    ("trap_5", "The skill is not expensive. What's expensive is the general agent you have to run just to read it."),

    # 5. Security
    ("sec_1", "Then there is security. The complaint text comes from outside, it is untrusted input. In three complaints, I hid instructions on purpose."),
    ("sec_2", "To be honest, none of them fell for it. Claude Code even left a note saying it did not follow the embedded instruction."),
    ("sec_3", "But the difference is structural. The model in A can't do anything, it only picks one of five words. The model in C has a terminal. If it gets fooled, in A one complaint goes to the wrong desk, in C a command runs."),
    ("sec_4", "And C made a mistake of its own. It first sent one complaint to the right department. Then it said, I sent it to the wrong place, let me fix that, and sent it again, to the wrong department. That can't happen in A, where the code sends the request, exactly once."),

    # 6. Volume
    ("volume_1", "So which one? Volume decides. If you handle thirty complaints a day, use C. It takes twenty minutes to write, and the difference is a few cents."),
    ("volume_2", "If it's tens of thousands a day, use A. If it's millions, take the model out of the loop too: label once with a big model, train a small classifier, and call the model only where the classifier isn't sure."),

    # 7. Close
    ("close_1", "So agents are dead is not true. What died is writing scaffolding from scratch for every field."),
    ("close_2", "Putting knowledge into files is almost always a good idea. Letting the model choose which file to read only makes sense when you don't know what's coming. A coding agent is that kind of job. A complaint line is not."),
    ("close_repo", "I put the code and all the measurement logs in the description. Run it yourself, and post your results in the comments."),
]
