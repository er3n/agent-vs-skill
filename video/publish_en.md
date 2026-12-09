# English upload

## Title
Anthropic Did NOT Kill AI Agents — I Tested Skills (278x More Tokens)

## Thumbnail
`video/build/out_en/thumbnail.jpg` (1280x720): "278x TOKENS / AGENTS ARE DEAD?". A custom thumbnail needs phone verification on the channel.

## Upload notes
- Altered or synthetic content: yes (the presenter's face and voice are AI generated).
- Subtitles: `video/build/out_en/video.srt`, English.
- Language: English. Not made for kids. No paid promotion.

## Description

A wave of videos says "Anthropic killed agents, it's all skills now". They all trace back to one conference talk
from late 2025: "Don't Build Agents, Build Skills Instead" by Barry Zhang and Mahesh Murag (Anthropic). Nothing
changed: that talk introduced skills, and the title was written to get attention.

So I measured it. The same customer complaint routing job, run three ways, on the same model, 50 times:

A. Fixed flow: one LLM call, my code sends the request
B. Custom agent: my own small loop, the model sends the request
C. General agent + skill: Claude Code with a skill folder

Result: all three routed 46-48 of the 50 complaints correctly. The general agent with a skill read 278 times more
tokens than one plain LLM call and was 12 times slower. Skills are not bad; this just isn't their job.

Measurement note: all three ran on the same local model (Qwen4-35B-A3B, llama.cpp); Claude Code was pointed at
that model too. Token and turn counts come from the architecture; timings are specific to my GPU. The 50
complaints are written in Turkish.

Code, logs and results: https://github.com/er3n/agent-vs-skill

The presenter, voice and music are AI generated (MiniMax H3, Chatterbox, ACE-Step); the measurements are real.

00:00 The viral claim
00:40 What the talk actually said
01:17 Agent vs skill
02:33 The race: A, B, C
03:43 Results
04:33 The hidden turn of a skill
05:16 Prompt injection
06:07 Which one to pick: volume
06:33 Conclusion

#claude #aiagents #claudecode #anthropic #llm
