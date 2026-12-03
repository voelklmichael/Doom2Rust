# Doom2Rust: How to Convert a Legacy C Codebase to Safe Rust

Speaker notes, in slide order. Talk length: 45 minutes.

## 1. loop

Pre-talk loop: put this up while people come in. Two minutes of the Rust build running in the browser (attract-mode demos), muted, looping. Step forward to the title slide when you start.

## 2. Doom2Rust

Welcome. This is a story of repeated failure, with a happy ending. 45 minutes total: about 5 min intro, 10 min failures, 20 min success including the live demo, 6 min outlook, 4 min questions.

## 3. Michael Völkl

Keep it to 30 seconds. Zrch runs a Rust-only backend, and I lead it: Rust is my day job, not a hobby I picked up for this project. Rust since early 2015, around the 1.0 release in May 2015, so I know the language well; this talk is about what the AI did with it.

## 4. Not a “rewrite it in Rust with AI” talk.

Say this early and plainly, it sets the frame for everything after. This is not someone who doesn’t know Rust asking an AI to “just rewrite it”. I write Rust every day; at Zrch the whole backend is Rust. I knew exactly what good Rust should look like, and I still could not have done this by hand in a reasonable time. Back in 2020, turning 50,000 lines of tightly coupled C into safe, idiomatic Rust as a hobby project would have been a crazy idea. The interesting part is what an expert plus AI can do now, and what it takes to get there.

## 5. What do you do with a microcontroller?

The technical aim: get DOOM running on a microcontroller. The board here is an M5Stack CoreS3 Lite. The shareware WAD (4.2 MB) is embedded in the firmware and read straight from flash. Give credit: others have done DOOM in Rust in parallel. room by sunsided (started May 2026) ports the same doomgeneric code base to Rust, module by module: each C module is replaced by a Rust one, and a test harness runs the original C functions next to the Rust ones to check they behave bit for bit the same. By its own description it is not idiomatic Rust yet. A different route to the same goal, and the same lesson: check against the original.

## 6. Why Rust for a legacy C codebase?

Keep this short; the audience needs no Rust knowledge. The point, on the click: Rust forces explicit decisions C never asked for. That is what makes the conversion hard, and what makes the result trustworthy.

## 7. The problem: 50,000 lines of legacy C

The source is doomgeneric, the portable fork of the original DOOM source. About 42,000 non-blank, non-comment lines in the compiled C files plus headers. The hard part is not the size, it is the coupling: almost 1,000 globals and pointer-based data structures.

## 8. Learn about AI-assisted code migration

DOOM on a microcontroller was the excuse. The real question was about AI-assisted migration. Started in February 2026 as a hobby project.

## 9. I failed miserably at all three.

Pause here. Then go through the three failed attempts, about 3 minutes each.

## 10. The whole repository at once

January and February 2026. I used Codex and tried every model it offered, and burned way too many tokens doing it. No model got the codebase as a whole to come out as working Rust. Instead the AI wrote lots of stub functions (stand-ins that compile but don’t do the real work) and took every shortcut it could. Nothing could tell it that was wrong: “it compiles” was the only check, and a stub compiles. To be fair, the same approach already worked for small tools back then: give the AI a small program, get a working Rust rewrite. It was the size and coupling of DOOM that broke it. Key message: 50,000 tightly coupled lines do not fit in anyone’s head, human or model. A better model alone did not fix that.

## 11. File by file

March and April 2026. Small, independent files translated fine. The codebase as a whole failed completely. Pointers confused the model most, above all the thinkers. Every thinker callback takes a void*; whether a thinker is a monster is decided by comparing its function pointer with P_MobjThinker and then casting it to mobj_t*; a removed thinker is marked by setting its function pointer to -1. None of that is in the types, it is a convention spread over many files, so a model looking at one file has to guess. Besides thinkers: linked lists, a custom allocator and raw WAD memory, none of which has a file-sized fix. The three reasons on the slide are what the later, successful attempt had to solve one by one.

## 12. The same check: is every other Keen dead?

Who is Keen? Commander Keen, the hero of id Software’s games before DOOM. DOOM II hides an easter egg in its secret level MAP32: Keen figures hang from the ceiling, and when you have shot all of them, a door opens to the exit. When the last Keen dies, a door opens; this loop checks whether any other Keen is still alive. In C, every thinker is a linked-list node with a void* callback. “Is this thinker a monster?” is answered by comparing its function pointer with P_MobjThinker, and then the node is cast to mobj_t*. A removed thinker is marked by setting its function pointer to -1. None of that is in the types: it is a convention you have to know, spread over many files. That is what confused the model when it worked file by file. In Rust the kind of thinker is an enum, ThinkerFn::Mobj, Door, Ceiling and so on, each with a callback that takes the right id type, and “removed” is ThinkerFn::Removed. The compiler checks it, and code like this just asks for the map objects. Honest caveat if asked: the Rust thinker runner is longer than the C one, one match arm per kind, and the kind is stored twice (in ThinkerFn and in the list’s payload), which could be merged later.

## 13. Write my own transpiler

Aug 14 to Sep 5: first an own C parser, then a type checker and a Rust code generator, function by function. Good engineering, wrong shape of problem: every C function needed a new mechanism (switch fallthrough, pointer-as-cursor, …), and the renderer, WAD layer, sound and menus were untouched. I was building tooling for a problem an existing tool had already solved.

## 14. What was missing

Transition into Part 3. These three things map to: oracles, small steps, tools. In early 2026 the model was part of the problem too; by the successful attempt it no longer was, and these three things made the difference.

## 15. Three weekends.Less than $20.

The successful attempt started on September 5. About 20 minutes for this part, including the live demo.

## 16. A tool does the mechanical part

Sep 5: first prompt 12:06, transpile committed 12:12, game running 12:20. Minor adjustments to the C code were necessary first, to make it suitable for c2rust: only two C idioms had to be fixed, masked out-of-bounds column reads, and signed integer overflow (release builds wrap like C). The goal was a rewrite in Rust, but that never meant I was not allowed to touch the C code: a small fix in the C source can save a lot of work on the Rust side. From here on the job is no longer translation, it is refactoring a running program. That changes everything.

## 17. Does it still behave exactly as before?

The most important thing in the repo. One wrong pixel or one extra random-number call changes a hash. It replaces trust with a check: nobody has to read 700k lines of diff. And it gives the AI a fast, objective feedback loop, which is what lets it work autonomously for hours. Technique for risky rewrites: record the expected values with the OLD code, then make the new code reproduce them; break one case on purpose to check the test can fail. Honest limit: the golden values come from the c2rust baseline, not from the original C.

## 18. DOOM’s random numbers come from a table

xkcd 221: the random number chosen by a fair dice roll. DOOM is not far off: P_Random just reads the next byte of a fixed table of 256 numbers, wrapping around. That is what makes DOOM deterministic: the same inputs give the same game, which is how demos are recorded as key presses only, and why the hash oracle works at all. One extra random call anywhere and every later number shifts, so the hashes change. And the table is not even fair: 90 of the 256 values never come up, 101 come up once, and 65 come up two to five times (145 five times). Its average is about 128 though, so for damage rolls nobody notices.

## 19. DOOM’s random numbers come from a table

xkcd 221: the random number chosen by a fair dice roll. DOOM is not far off: P_Random just reads the next byte of a fixed table of 256 numbers, wrapping around. That is what makes DOOM deterministic: the same inputs give the same game, which is how demos are recorded as key presses only, and why the hash oracle works at all. One extra random call anywhere and every later number shifts, so the hashes change. And the table is not even fair: 90 of the 256 values never come up, 101 come up once, and 65 come up two to five times (145 five times). Its average is about 128 though, so for damage rolls nobody notices.

## 20. One PR, one idea, hashes unchanged

Every step kept the game running and the hashes identical, plus no new compiler warnings. Example: moving all 985 global variables into one GameState struct took about 96 small “bridge collapse” PRs. Session time is elapsed time with sessions and sub-agents often running in parallel, not hours of my typing.

## 21. What we actually did

Roughly in order; tracks overlapped. Left: getting to safe Rust. After c2rust (Sep 5): strings to &str, boolean to bool, duplicate types merged. On Sep 6 the thinker/action union became the StateAction and ThinkerFn enums. Then the globals: file by file, each file’s static mut variables became that file’s part of one GameState struct, first reached through a global accessor (the “bridge”), about 50 phases. Then the “bridge collapse”: &mut GameState passed down from main as a function argument, about 96 PRs, done Sep 12; 985 static mut variables to zero. Pointers mostly became typed indices rather than references: arena ids for map objects and thinkers, Vec indices, lump numbers; intrusive linked lists became Vecs and the zone allocator was deleted. extern "C" callbacks became safe fn pointers. Sep 18, the unsafe sprint: 21,000 unsafe lines to 198, and deny(unsafe_code) on. Right: making it Rust, and taking it places. Wrappers like Fixed (with * and / operators) and Angle instead of raw integers; Rust enums for the C enums including the big sprite, state and mobj tables (strictly, that started on Sep 12); a shared clippy lint table, unwrap forbidden, 43 long functions split. The engine went no_std behind DoomPlatform and DoomFileSystem traits, which made the microcontroller and the browser two small implementations. Then sound (effects and OPL music), and a performance fix that removed two copies per frame.

## 22. From 48,430 unsafe lines to zero

Each drop came from a different technique: globals into one GameState, raw pointers into typed arena indices, Vecs instead of the zone allocator, and finally a one-day sprint on Sep 18 (10 PRs) that took about 21,000 unsafe lines to 198. The 198 left are the X11 window glue (real FFI to Xlib). The engine has #![deny(unsafe_code)] on, so the compiler enforces the zero. Fun fact: the unsafe SHARE went up on Sep 6 (33 % to 69 %) because the boilerplate was deleted first.

## 23. A setup the AI can work in

The bar: identical hashes, no new warnings, one PR per step, stacked PRs merged in order. Lesson from the notes: my own big status file grew to 134 KB and went stale; short per-topic notes and the PR trail stayed trustworthy. Concrete examples worth showing: the oracle script that hashed the whole world state (later a cargo test), and a call-graph script that listed which unsafe functions call no other unsafe function, so the conversion could go leaves first, layer by layer, instead of file by file.

## 24. Things C got away with

The function-pointer one is the best story: about 74 action functions declared with empty parentheses, stored through a no-argument pointer, called with one or two arguments. Works only because x86 calling conventions don’t care. Rust forced each function to say what it takes, and that is what made the same engine portable to a chip with a different ABI. The tri-state bool was caught before merge; the rule “grep for memset with a non-zero fill before making a field bool” came out of it.

CLICK: the remark fades in over the slide. Don’t let the slide sound like criticism of id Software. That code shipped, ran on the PCs of 1993, and earned a lot of money. Relying on behaviour that works on every machine you actually ship to is a margin you chose, not a bug you missed. Rust moves the edge: the compiler now checks the margin for you, which is what made a microcontroller and a browser possible. But the lesson stays the same: work at the edge, keep a margin, don’t chase perfect.

## 25. Time to re-align our expectations.

Picks up the overlay from the slide before. Our idea of “good” has moved: what id Software shipped in 1993 would not pass a code review today, and that is fine, standards rise. But the same applies the other way: AI-written code does not need to meet the standard we set for hand-written code in 2020. Like DOOM, it needs to work, with a safety margin: tests, oracles, a compiler that checks for you. Right now, while the tools change this fast, we have to re-align what we expect, neither the old bar nor perfection.

## 26. Faster than the C original

The first wall-clock measurement said Rust was about 13 % slower. Profiling showed why: every frame allocated and zeroed a fresh 1 MB buffer, converted into it, repacked it, and the X11 layer copied it once more. C converts straight into the screen buffer. One PR (#502) removed both copies, and the frame hashes passing unchanged proved not one pixel changed. Caveat: this machine is noisy, so the ranges are best-of-several. Binary size is not a fair comparison (Rust links std statically).

## 27. On the ESP32-S3: 2.9 → 29 fps

DOOM’s game clock runs at 35 tics per second, so ~29 fps is close to the ceiling. Only one engine change was made for the chip: #[inline(never)] on five constructors, because the Xtensa linker ran out of literal range. The full commercial game does not fit; the shareware episode does.

## 28. The same function: c2rust output on Sep 5, and today

Walk through it: raw pointers became a typed id (MobjId) into an arena; the function only gets the part of the state it needs (PMobjState), not the whole game; Angle and Fixed are their own types, so the angle knows its own sine and cosine and fixed-point multiplication is just *; no unsafe, no C ABI, Rust naming. Same behaviour: the oracle hashes are identical. Detail if asked: fixed-point multiplication rounds, so it is not associative; the rewrite of all 126 FixedMul calls kept the original grouping wherever it matters.

## 29. Start versus today

Lines are non-blank, non-comment; treat them as rough, since data-table layout alone moved the count by 13k lines in one commit. The cast count is from Sep 6 and the warning baseline from early in the refactor. What is left: the X11 glue still has unsafe (real Xlib FFI), and there are ~225 unwrap() calls and ~90 panics that mirror the original I_Error.

## 30. Let’s play.

About 5 minutes. Board: check it is charged and on the venue Wi-Fi (or its own access point “CoreS3-DOOM”). Do NOT quit the game from the menu: quitting powers the board off. Fallback: ~/Videos/doom2rust-browser-demo.mp4 (2 min of the browser build: title screen and the attract-mode demos, with sound). Browser: the shareware WAD is built in; a WAD file can be dropped on the page. The QR code on the slide opens https://voelklmichael.github.io/Doom2Rust/, so the audience can play along on their phones.

## 31. “One engineer, one month, one million lines of code.”

About 6 minutes for Part 4. Source: Galen Hunt’s LinkedIn post (December 2025) about using AI and algorithms to translate C and C++ to Rust at scale: “Our North Star is ‘1 engineer, 1 month, 1 million lines of code’.” Context worth knowing if asked: the press turned it into “Microsoft rewrites Windows in Rust by 2030”; the post was edited afterwards, and Microsoft said it has no plans to rewrite Windows with AI. Read the quote out, then compare with this project on the next slide.

## 32. How close are we?

The numbers: this project did about 50,000 lines in about 89 hours of measured session time, roughly 560 lines per hour. The North Star is 1,000,000 lines in a month of about 160 working hours, roughly 6,250 lines per hour. That is a gap of about 11×. Counted in calendar time instead (12 days for 50,000 lines, about 125,000 lines per month), the gap is about 8×. So: roughly an order of magnitude away, for one person. And the North Star is about C++, which brings classes, templates and inheritance that plain C does not have. What would have to scale: the oracle (one per codebase, and most codebases are not deterministic like DOOM), review of hundreds of PRs, and cost; this project used about 25,000 tool calls in the final attempt alone.

## 33. What the developer still did

The third one: on Sep 11 the AI closed the global-state track, calling the last accessor “permanent” because of supposed C-ABI constraints. None of them were real. I asked to reopen it; the next session audited from scratch and finished it. Lesson: a “done” is only as good as the audit behind it. The AI also misjudged in the other direction: it estimated the allocator removal as “hundreds of call sites”, and it was about 30.

## 34. Impossible

All three estimates came from the AI, and all were made with care. The work is so much faster, and its shape so different from what we are used to, that our intuition for “how long” no longer works. What that means for planning: don’t trust one number up front. Cut the work into small steps that can each be verified, and estimate again after every few of them.

## 35. Should you learn to use AI?

Close the loop to the three questions from the start. Could the AI do it on its own? Not without the setup. Could I get the AI to do it at all? Yes, once I stopped asking for translation and started building checks. Could the AI do it better than I could? With the setup: yes, much better.

## 36. The code is open. Have a go.

Invite the audience to pick it up. Try it yourself: play in the browser (QR code on the next slide), build it on Linux, or flash a CoreS3. Improve the graphics. Improve the sound. Translate it: the same approach, with an oracle and small steps, works for other languages too.

## 37. Thank you.

About 4 minutes of questions.
