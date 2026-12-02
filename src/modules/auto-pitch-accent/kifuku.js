// Decides when a numeric pitch is 起伏 without a PAOverride of -1.
// A word qualifies when the accent is on the second-to-last mora of
// WordReadingHiragana and the word is a verb.

const JPMN_KIFUKU_SMALL_KANA = new Set(Array.from("ぁぃぅぇぉゃゅょゎァィゥェォャュョヮ"));

function jpmnIsKana(character) {
  const code = character.codePointAt(0);
  return (code >= 0x3040 && code <= 0x309f) || (code >= 0x30a0 && code <= 0x30ff);
}

function jpmnMoraCount(text) {
  const morae = [];
  let i;
  for (const character of String(text || "")) {
    if (!jpmnIsKana(character)) {
      continue;
    }
    if (JPMN_KIFUKU_SMALL_KANA.has(character) && (i = morae.length) > 0) {
      morae[i - 1] += character;
    } else {
      morae.push(character);
    }
  }
  return morae.length;
}

function jpmnContainsExactString(text, pattern) {
  if (typeof pattern !== "string" || pattern.length === 0) {
    return false;
  }
  const escaped = pattern.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  // The string must appear as written, and must not be the prefix of a longer word.
  const matcher = new RegExp("(?:^|[^A-Za-z])" + escaped + "(?![A-Za-z])");
  return matcher.test(String(text || ""));
}

function jpmnIsVerb(isVerbText, partOfSpeechText, patterns) {
  // Any value in isVerb marks the word as a verb and ignores PartOfSpeech.
  if (String(isVerbText || "").trim().length > 0) {
    return true;
  }
  if (!Array.isArray(patterns)) {
    return false;
  }
  return patterns.some((pattern) => jpmnContainsExactString(partOfSpeechText, pattern));
}

function jpmnPenultimateCounts(readingHiragana, pitchMoraCount) {
  // The accent number indexes the moras the overline is drawn on. That list
  // is what makes a penultimate accent look like nakadaka. WordReadingHiragana
  // is the fallback when that list is not available. A value such as 食べる
  // only contains the kana べる, so it cannot veto the drawn reading.
  if (typeof pitchMoraCount === "number" && pitchMoraCount >= 2) {
    return [pitchMoraCount];
  }
  const fromField = jpmnMoraCount(readingHiragana);
  return fromField >= 2 ? [fromField] : [];
}

function jpmnIsAutoKifuku(pos, readingHiragana, isVerbText, partOfSpeechText, patterns, pitchMoraCount) {
  const position = typeof pos === "number" ? pos : Number(pos);
  if (!Number.isFinite(position)) {
    return false;
  }
  const penultimate = jpmnPenultimateCounts(readingHiragana, pitchMoraCount).some(
    (moraCount) => position === moraCount - 1
  );
  if (!penultimate) {
    return false;
  }
  return jpmnIsVerb(isVerbText, partOfSpeechText, patterns);
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    jpmnMoraCount: jpmnMoraCount,
    jpmnContainsExactString: jpmnContainsExactString,
    jpmnIsVerb: jpmnIsVerb,
    jpmnIsAutoKifuku: jpmnIsAutoKifuku,
    jpmnPenultimateCounts: jpmnPenultimateCounts,
  };
}
