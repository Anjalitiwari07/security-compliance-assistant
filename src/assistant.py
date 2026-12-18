"""Grounded answer builder with gap flagging.

Answers are assembled only from retrieved public control summaries.
Every claim cites a control id. If confidence is low, the assistant
flags a possible coverage gap instead of guessing. In compliance work,
a confident wrong mapping is worse than saying not sure.

The optional LLM adapter stub is clearly marked and not used by
default. No API key is needed to run this project.
"""

LOW_CONFIDENCE = 0.10
GAP_WORDS = ["no evidence", "not tested", "never reviewed", "no owner",
             "missing", "not enabled", "disabled", "no mfa", "shared account"]


def answer(question, results):
    gap_flags = [w for w in GAP_WORDS if w in question.lower()]
    if not results or results[0][0] < LOW_CONFIDENCE:
        return {
            "answer": "No matching control found with enough confidence. "
                      "This may be a coverage gap. Add the system, data type "
                      "or finding detail and try again, or escalate to a reviewer.",
            "citations": [],
            "grounded": False,
            "gap_flags": gap_flags + ["low retrieval confidence"],
        }
    lines = ["Relevant public controls for this finding or question:"]
    citations = []
    for score, doc in results[:3]:
        lines.append(
            f"- [{doc['id']}] {doc['title']} ({doc['framework']}, score {score}): "
            f"{doc['summary']} Evidence to collect: {doc['evidence']}."
        )
        citations.append(doc["id"])
    if gap_flags:
        lines.append(
            "Gap flags detected in your input: " + ", ".join(gap_flags) +
            ". Treat this as an open finding until evidence is collected."
        )
    return {"answer": "\n".join(lines), "citations": citations,
            "grounded": True, "gap_flags": gap_flags}


def grounding_check(answer_obj, valid_ids):
    return all(c in valid_ids for c in answer_obj["citations"])


class LlmAdapterStub:
    """Optional. Not used by default, no key needed to run the project.

    To use Gemini later: read the key from an environment variable, send
    retrieved controls plus the question as context, instruct the model
    to answer only from that context and cite control ids, then run
    grounding_check on the result before showing it.
    """

    def rewrite(self, question, retrieved_controls):
        raise NotImplementedError(
            "Adapter stub only. The default grounded answer needs no API key."
        )
