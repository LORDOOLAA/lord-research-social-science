<!-- Written for this repository, not copied from anywhere. The vendored skills that link
     here were taken from pedrohcgs/claude-code-my-workflow at fe707746, where the rule
     lives in `.claude/rules/post-flight-verification.md`; that file is the one they cite, and this is the core's own statement
     of the same rule, cut to what those skills actually need. -->

# Post-flight verification

What to check before a document that cites the literature is saved, sent or committed.
Citations are the part of a draft most likely to be wrong, and the wrongness is invisible:
a plausible author and year with a plausible title reads exactly like a real one.

## When this runs

Before saving a research spec, a related-work section, a literature table, a bibliography,
or any document whose claims rest on a citation. It runs on the document, not on the notes
the document was written from.

## What is checked

For every citation, in order:

1. **It exists.** The work resolves in a database (Crossref, PubMed, arXiv, OpenAlex, the
   publisher's own page) and the identifier (DOI, PMID, arXiv id) is recorded.
2. **The authors and year match** the record, including the order of authors and the
   spelling of surnames.
3. **The venue matches**: journal, conference, or press, and the year of the version cited.
4. **The claim matches the work.** The sentence the citation supports is a claim the cited
   work actually makes. This is the one a database cannot check; it needs the abstract at
   minimum, and the relevant section where the claim is specific.
5. **The link resolves** to the work, not to a search page or a dead DOI.

## What happens when a citation fails

- If it cannot be found: remove it. Do not keep it with a note to check later; a document
  that circulates with an unverified citation is worse than one with a gap.
- If it exists but says something else: fix the sentence or replace the citation. Do not
  soften the sentence until it is unfalsifiable.
- If it exists but the details are wrong (year, venue, author order): correct them from the
  record and note the correction.
- If it cannot be checked because the source is offline or restricted: say so in the
  document, next to that citation, in plain words.

## What the check leaves behind

A line in the document or its companion note: how many citations were checked, how many
resolved, how many were corrected, and how many could not be verified and why. A document
that says "24 citations checked, all resolved" is worth more than one that says nothing.

## What this does not cover

It does not check that the literature review is complete, that the right papers were
chosen, or that the argument is sound. Those are review questions. This rule is only about
whether the citation is real and says what it is claimed to say.
