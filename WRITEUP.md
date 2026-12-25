# COMP 440 HW3 write-up

Name: Colin Mathews

Type each answer after the `>` under its question. An answer can run over several lines, but a blank line
ends it: to start a new paragraph, put a line with just `>` between the two. In a table, fill every cell
of every numbered row. Claude may paste a program's output where a question asks for it, but never an
answer. The homework page ticks a step when every answer in its section is filled in.

## Learning goals

In this homework you will:

- Understand what makes a program an *agent*. You will study a language model that picks the next Wikipedia search query, reads the page that comes back, and decides when to stop.
- Gain hands-on experience with the loop around the model by designing it yourself: its tools, its instructions, and its limit of 12 lookups.
- Compare the agent with two simpler methods on your claims, and measure how effective each one is.
- Check the agent's evidence yourself, and decide whether accuracy alone is a fair measure of it.

For extra credit, in Part 3, you find out why the agent fails on your claims, make one change, and see where Wikipedia, which is written by its volunteer editors, is thin, out of date or wrong.

# Part 0: Set up and check one claim

## 0a. Get your copy running

There is nothing to write for this step except your name, after `Name:` at the top of this file.

## 0b. Ask the model to check a claim without tools

What verdict did the model give (*supported*, *refuted* or *doesn't say*), and what reason did it give? Quote the lines of the output that show them.

> doesn't say; "since the claim couldn't be confirmed from memory"

## 0c. Give it one search

Which Wikipedia page did it read? Quote the line of the output that shows it.

> "The provided Wikipedia text identifies Terry Riley as the composer of Persian Surgery Dervishes but does not mention his birth date, so the June 24, 1935 claim cannot be confirmed or refuted from it."

Did that page have what is needed to check the claim? If not, why do you think the search led there?

> It did not. The search most lilkely lead them there because it's the main page for Persian Surgery Dervishes. 

## 0d. Run the agent and read its trace

In one or two sentences, how did the agent get from the claim to its verdict? Point to the trace entries by their numbers.

> The agent started on the page for the album, then moved to Terry Riley's page after its first search yielded no results

Which lookup would you have done differently, and how? If none, which one surprised you?

> The fact that it wouldn't search for Terry Riley initially is surprising to me. 

Describe Wikidata briefly. Why may it be important to this task?

> Wikidata is Wikipedia information in a machine-readable format, which is important for this task becasue it allows the agent to avoid the granularity of information on Wikipedia. 

# Part 1: How the agent works

## 1a. Design the loop

Your loop should repeatedly call the model with the message history so far, and ask for its next reply. It should check whether the model has given an answer yet. If not, it should make the lookups that reply asks for, and add what they return to the history. It should also pay attention to whether the loop has reached its limit: a claim that runs out of lookups cannot be decided. One limit is set for you: 12 lookups for a claim.

The Background and an example outline are under 1a on the homework page, and in [instructions/part1.md](instructions/part1.md#1a-design-the-loop).

Write your outline of the loop in the code block: what it remembers, what it repeats, and every way it stops.

```
Ask the model for a reply and perform its requested lookups individually, saving each result and increasing the counter after each lookup. Send all results together before asking the model again. If the reply also contains an answer, return it after processing the lookups and stop. If the requested lookups exceed the remaining allowance, perform only those within the limit and report the skipped lookups. Once the limit is reached without an answer, ask the model one final time using the information collected. If it provides an answer, return it and stop. If it requests additional lookups instead, stop with no verdict.
```

List each thing your loop remembers from one turn to the next, and say what would go wrong without it.

> - Original claim: Without it, the model would forget what it is trying to verify.
- Model instructions: Without them, the model would forget the rules it needs to follow.
- Previous lookup requests: Without them, the model might repeat searches unnecessarily.
- Previous lookup results: Without them, the model would lose the evidence it has gathered.
- Skipped lookup notifications: Without them, the model would not know which requested searches were not performed.
- Lookup counter: Without it, the agent would lose track of how many lookups it has performed.
- Lookup limit: Without it, the agent could continue searching indefinitely.

Now open `reference_loop.py` and compare it with your loop. Describe one difference in the code, and how it changes what the agent does.

>My loop processes all requested lookups before accepting an answer, while the reference immediately accepts an answer before performing any lookups.

## 1b. Be the agent

The claim: "Vic & Anthony's Steakhouse is located at the American casino that was combined with the California Club. The casino is owned by Landry's, Inc."

List your lookups, in order. Ask Claude to paste every column but the last from `runs/part1/lookups.jsonl`. Type "Why you chose it" yourself.

| # | Tool | What you asked for | Why you chose it |
|---|---|---|---|
| 1 | search | query: "the rolling stones" | misunderstanding|
| 2 | search | query: "Vic & Anthony's Steakhouse" |Wanted more info on the steakhouse |
| 3 | wikidata | entity: "Landry's", property: "the California Club" | Tried to find something on Cal Club|
| 4 | wikidata | entity: "Landry's", property: "owned by" |Same deal as the last one |
| 5 | search | query: "Landry's, Inc" | More info on Landry's|
| 6 | search | query: "Golden Nugget Casinos" | Following trail from last one|

What is your verdict on the claim, and which sentence or sentences from what you read is it based on?

> Landry's owns the restaurant, not the casino. Could not verify the California Club part of it. Based on the fact that I read Landry's owns Golden Nugget Restaurants not casinos. 

## 1c. Watch the agent work

List the three traces you read closely. At least one should be a claim the agent got wrong (if it got any wrong).

| # | Claim (first few words) | Articles | Did it match the dataset's label? | Did it get there for a good reason? Why or why not |
|---|---|---|---|---|
| 1 |Myles Kennedy and Robert Palmer |2 articles |Yes | Both articles describe Myles Kennedy as a singer and songwriter (Kennedy also a guitarist) and Robert Palmer as a singer and songwriter. Wikidata lists "musician" for both, and "singer-songwriter" for both, so all three occupations are shared, though Palmer's Wikidata entry doesn't list "singer" separately|
| 2 |Scotland holds both |3 articles |No |The claim is ambiguous: it doesn't name the landmark. |
| 3 | The quartets that released| 3 articles|Yes|One Thousand Years of Trouble is by Age of Chance, described as an alternative rock-dance band, and Vector is by Haken, described as a progressive metal band; neither article says the group is a quartet, and the Haken article calls it metal rather than rock, so the claim can't be confirmed as stated. |

Which trace did you find most interesting, and what did the agent do well or badly in it?

>I found the last one most interesting as I wouldn't expect it to make that ruling based on such a small piece of information. 

## 1d. Write the agent's instructions

What changed in the agent's traces after you wrote your instructions? Give one claim as an example.

> The agent's traces were longer. In the quartets claim, the agent took an extra lookup to come to the same conclusion as before. 

## 1e. Start the full run, and predict

Predict the share of claims each version will get right (its verdict matches the dataset's label), as a percentage. A guess is fine; the reasons are what I grade.

| Version | 2 articles | 3 articles | 4 articles | Why you think so |
|---|---|---|---|---|
| No tools | 60% | 50% | 40% | The model relies entirely on prior knowledge and is more likely to make mistakes as claims become more complex. |
| One search | 75% | 65% | 55% | One search gives relevant evidence, but it might not contain enough information to verify every part of the claim. |
| Agent | 90% | 85% | 80% | The agent can/will break claims into smaller pieces, perform multiple lookups, and gather evidence from different sources before reaching a verdict. |

How many lookups will the agent make per claim, on average? Why?

> I would guess 4-6 beacuse I ask it to break claims into smaller verifiable statements. 

# Part 2: The agent against the baselines

## 2a. Compare accuracy

Ask Claude to paste the report of your full run, from `runs/part2/report.txt`, into the empty block below.

```
Share of claims where the verdict matched the label:

                          no-tools  one-search       agent
HoVer, 2 articles         20/34       17/34       22/34   
HoVer, 3 articles         23/33       16/33       25/33   
HoVer, 4 articles         18/33       17/33       18/33   
All                       61/100      50/100      65/100  

HoVer, supported          15/50        0/50       26/50   
HoVer, not supported      46/50       50/50       39/50   

Average per claim:

                         lookups   seconds
no-tools                     0.0       3.4
one-search                   2.0       4.4
agent                        5.8       9.7

Results with no verdict: 1 (for example a refusal, or out of lookups). They count as wrong. The results viewer lists them on this run's page, under "Claims with no verdict, or that stopped with an error".
```

How do the results compare with your predictions? Where were you furthest off? Use the numbers from your run, by number of articles.

> I underestimated the no-tools version and overestimated the performance of both the one-search version and the agent. I was furthest off on the agent's performance for claims requiring four articles, where I predicted 80% accuracy but it achieved only 54.5%, a difference of 25.5 percentage points. I also expected accuracy to consistently decrease as the number of articles increased, but both the agent and the no-tools version performed best on claims requiring three articles.

My lookup prediction was much more accurate. I predicted an average of 6 lookups per claim, and the agent averaged 5.8. This suggests that I correctly estimated how much research the agent would perform but overestimated how effectively it would use that information to reach the correct verdict.

Does the gap between the agent and the one-search baseline grow with the number of articles? What in the claims or the traces explains what you see?

> No, the gap does not consistently grow with the number of articles. For two articles, the agent outperformed the one-search baseline by 14.7 percentage points. For three articles, the gap increased to 27.3 percentage points (75.8% vs. 48.5%), but for four articles, it decreased to just 3.0 percentage points. One possible explanation is that the agent benefits from multiple lookups when verifying moderately complex claims, but struggles to connect evidence across four articles.

The no-tools baseline read nothing. How did it do, and what does that tell you about these claims?

> The no-tools baseline achieved 61% overall accuracy, getting 58.8% of two-article claims, 69.7% of three-article claims, and 54.5% of four-article claims correct. It performed surprisingly well considering it didn't read, and finished only four percentage points behind the agent. These numbers suggest that some claims can be answered using prior knowledge or patterns in how the claims are written. However, it correctly classified 46 out of 50 unsupported claims compared to only 15 out of 50 supported claims, suggesting that much of its success came from favoring the unsupported verdict as opposed to actually verifying facts.

## 2b. Check the evidence yourself

Fill in one row for each of the first five claims in your full run, in the order of the claims file, where the agent's verdict is *supported* or *refuted*.

| # | Claim (first few words) | Agent's verdict | Matched the dataset's label? | Does the quoted evidence support that verdict? | Why or why not |
|---|---|---|---|---|---|
| 1 | Gregg Rolie and Rob Tyner, are not a keyboardist | Refuted | No | Partly | Quote confirms Rolie is a keyboardist, but nothing says Tyner is. The agent read the claim as "neither is," while the label shows "not both are." |
| 2 | Patrick Mercer was suspended in April 2014 | Refuted | No | Partly | Quotes show Mercer resigned before any suspension took effect. That is true, but a strict reading that conflicts with the label. |
| 3 | This man directed the film Eve's Leaves | Doesn't say | No | Partly | Quotes cover the directors and Demy's musicals, but nothing compares their actual musical counts. One quote came from a search snippet instead of a page the agent read. |
| 4 | Queen Medb of Connacht made her invasion | Supported | Yes | Yes | Quotes cover both halves: Medb's war on Ulster and Scots being spoken in parts of Ulster. |
| 5 | John McTiernan is the director of 1999 American heist film | Refuted | Yes | Yes | Quotes show the film's stars don't include Vonda N. McIntyre, which refutes the claim. The Boehmer detail went unchecked but didn't matter. |

Of the five, how many matched the dataset's label, and for how many of those does the quoted evidence support the verdict?

> 3/5 matched the datasets label, and I didn't think that any of those fully had quoted evidence that supported the verdict. As I explained above, there are holes in each of the traces mentioned.

Is accuracy alone a good measure of this agent? Why or why not?

> It's probably not the best because it has no indicator of whether the agent reached the verdict in a proper manner. 

# Part 3 (extra credit): Why the agent fails, and one change

## 3a. Sort the failures

Fill in one row for each of the first eight failures in your full run. They are rows 1 to 8 of the claims table for runs/part2 when "Result" in "The agent" box is set to "does not match the dataset's label (any reason)". If you have fewer than eight, fill a row for each and delete the rest.

| Row | Claim (first few words) | Kind of failure (yours) | The entry of the trace that shows it | Is the dataset's label right? (yes, no or can't tell) | Kind of failure (Claude's) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
| 4 | | | | | |
| 5 | | | | | |
| 6 | | | | | |
| 7 | | | | | |
| 8 | | | | | |

Where did you and Claude disagree, and who do you think is right?

>

Which kind of failure was most common? If no kind repeats, say which failure you will aim at in 3b, and why.

>

## 3b. Make one change

What did you change, and why did you expect it to help?

>

How many of your evaluation claims did the agent match before the change and after it? Which of your failures from 3a now match?

>

Quote one claim the agent matched before the change and not after it, if there is one, and say what you think happened. If there is none, say so.

>

## 3c. Write it up

What does the agent's loop add over one search, what does it cost, and when would you not use an agent for a job like this? Use your numbers from Part 2 and Part 3.

>

What did your claims show you about Wikipedia as a source? Where it was thin or wrong, why might that be, given who writes it?

>

Your numbers rest on 100 claims. Which of your conclusions would you trust on another 100 claims, which might be chance, and what would you measure to find out?

>
