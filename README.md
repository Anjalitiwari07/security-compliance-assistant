# Security and Compliance Assistant

I work with compliance reporting in my day job. I wanted to learn
retrieval and evaluation properly, so I built this small project on
public data.

You give it a security finding in plain words. It finds the relevant
public controls, cites them, suggests evidence to collect, and flags
gaps. If it is not confident, it refuses instead of guessing. In
compliance work a confident wrong answer is worse than no answer.

No employer data is used anywhere. This is a learning project, not
audit advice.

## Data

34 short control summaries that I paraphrased myself from public
frameworks. Not copied text.

- NIST SP 800-53, 10 controls
- CIS Controls, 8 controls
- OWASP Top 10, 8 categories
- SOC 2 criteria, 8 criteria

They live in `src/controls_data.py`.

## How it works

```
finding text
  -> tokenise, remove stopwords
  -> TF-IDF search over the 34 summaries (cosine similarity)
  -> top 5 controls with scores
  -> answer built only from retrieved records, with citations
  -> grounding check, every citation must exist in the data
  -> refuse and flag a coverage gap if confidence is low
```

I started with TF-IDF on purpose. No API key, no cost, and I can
explain every score. Embeddings are the next step, and I want to
compare them against this baseline instead of just assuming they are
better.

There is a small LLM adapter stub in `src/assistant.py`. It is not
used. If I wire a model in later, it will only get the retrieved
controls as context and the grounding check will run on its output.

## Run it

Pure Python 3 standard library. Nothing to install.

```
python3 src/evaluate.py
python3 src/cli.py "no MFA on remote access for administrators, evidence missing"
python3 src/cli.py
```

Tests need pytest, that is the only optional dependency.

```
python3 -m pytest tests -q
```

## Results

36 findings that I wrote by hand, plus 4 questions that should get a
refusal. The first 20 findings use normal audit language. The other
16 are paraphrased the way a person would actually say it, avoiding
the control words on purpose. Those are much harder.

```
Controls indexed: 34
Questions: 36 plus 4 refusal cases
Precision at 5: 0.426
Hit rate at 1: 0.667
Hit rate at 3: 0.778
Grounding pass rate: 1.000
Refusal correct: 4/4
```

Honest notes on these numbers.

On the first 20 easy findings, hit rate at 1 was perfect. That
looked too good, so I added the paraphrased ones. They dropped hit
rate at 1 to 0.667. TF-IDF matches words, not meaning. When someone
says "people who left can still sign in" instead of "dormant
accounts", it misses. That is the main thing embeddings should fix,
and now I have a set that can prove whether they do.

Precision at 5 is 0.426. Partly real, partly labelling. Most
findings only have 1 to 4 acceptable controls, so slots 4 and 5 are
often related but not labelled acceptable by me.

Grounding is 1.000 because answers are assembled from retrieved
records only. No citation can be invented. That part I trust.

Refusals worked on all 4 outside questions. Small set though.

The evaluation script prints the misses at the end. I kept them
visible instead of tuning the questions until they passed.

## What did not work

- Paraphrases with no shared words. Two findings returned nothing
  useful at all. Word matching has a hard limit here.
- My first evaluation set was too easy and gave perfect scores.
  Perfect scores on a hand made set usually mean the set is wrong,
  not that the system is great.
- Gap flagging is just a word list. It catches "missing" and "not
  tested". It will miss other phrasings.

## Limitations

- Only 34 controls. Real frameworks have hundreds.
- Summaries are my paraphrase for learning. Check the official
  framework text before using any mapping in real work.
- No access control, no deployment, no user data. Local project.

## Next

1. Add embeddings and compare TF-IDF, embeddings and hybrid on this
   same evaluation set.
2. Grow the corpus and the golden set together, so metrics stay
   honest.
3. Expose search and mapping as tools, with an audit log of what
   was retrieved for each answer.

## What I learned

Retrieval quality is mostly data quality. Clear summaries mattered
more than the algorithm. Evaluation needs acceptable answer sets,
not one right answer, because control mapping is many to many. And
writing harder test questions taught me more than the first version
of the code did.
