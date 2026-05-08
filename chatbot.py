import csv
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple


# Common stopwords used during preprocessing.
STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "how", "i", "in", "is", "it", "of", "on", "or", "please",
    "scheme", "schemes", "tell", "the", "to", "us", "what", "which", "who",
    "with", "you", "your", "me", "my", "about", "need", "want", "show",
    "find", "give",
}


# Indian states and a few common category keywords for basic entity extraction.
STATE_KEYWORDS = [
    "andhra pradesh", "arunachal pradesh", "assam", "bihar", "chhattisgarh", "goa",
    "gujarat", "haryana", "himachal pradesh", "jharkhand", "karnataka", "kerala",
    "madhya pradesh", "maharashtra", "manipur", "meghalaya", "mizoram", "nagaland",
    "odisha", "punjab", "rajasthan", "sikkim", "tamil nadu", "telangana",
    "tripura", "uttar pradesh", "uttarakhand", "west bengal", "all", "india",
]

CATEGORY_KEYWORDS = [
    "farmer", "student", "women", "health", "business", "entrepreneur", "youth",
    "senior", "child", "worker", "disabled", "sc/st", "schedule caste",
]

SCHEME_QUERY_HINTS = [
    "scheme", "schemes", "yojana", "yojan", "benefit", "benefits", "eligibility",
    "apply", "application", "grant", "subsidy", "scholarship", "pension", "insurance",
    "loan", "welfare", "support", "assistance", "farm", "farmer", "kisan", "women",
    "woman", "female", "health", "medical", "student", "education", "business", "startup",
]

INSURANCE_AGRI_HINTS = {
    "crop", "crops", "farm", "farmer", "kisan", "agri", "agriculture", "fasal", "bima",
}

# Query expansion and normalization for improved NLP matching.
TOKEN_NORMALIZATION = {
    "maharastra": "maharashtra",
    "karnatak": "karnataka",
    "yojna": "yojana",
    "yojna": "yojana",
    "mahila": "women",
    "ladki": "girl",
    "kisan": "farmer",
}

QUERY_SYNONYMS = {
    "farmer": ["kisan", "agriculture", "agri"],
    "student": ["scholar", "education", "study"],
    "women": ["woman", "female", "mahila"],
    "health": ["medical", "hospital", "insurance"],
    "benefit": ["benefits", "support", "assistance"],
    "yojana": ["scheme", "schemes", "program"],
    "eligibility": ["eligible", "criteria", "qualification"],
}


@dataclass
class QueryEntities:
    category: Optional[str] = None
    state: Optional[str] = None


@dataclass
class CompareRequest:
    left: str
    right: str


class SimpleTfidfVectorizer:
    def __init__(self):
        self.document_count = 0
        self.document_frequency: Dict[str, int] = {}
        self.idf: Dict[str, float] = {}

    def fit(self, texts: List[str]) -> "SimpleTfidfVectorizer":
        self.document_count = len(texts)
        counts: Dict[str, int] = defaultdict(int)
        for text in texts:
            tokens = set(text.split())
            for token in tokens:
                counts[token] += 1
        self.document_frequency = dict(counts)
        self.idf = {
            token: math.log((1 + self.document_count) / (1 + frequency)) + 1.0
            for token, frequency in self.document_frequency.items()
        }
        return self

    def transform(self, text: str) -> Dict[str, float]:
        tokens = text.split()
        if not tokens:
            return {}

        term_counts = Counter(tokens)
        total_terms = len(tokens)
        return {
            token: (count / total_terms) * self.idf.get(token, 0.0)
            for token, count in term_counts.items()
        }


class SimpleNaiveBayesClassifier:
    def __init__(self):
        self.class_counts: Dict[str, int] = {}
        self.token_counts_by_class: Dict[str, Counter] = {}
        self.total_tokens_by_class: Dict[str, int] = {}
        self.vocabulary: set[str] = set()
        self.classes_: List[str] = []

    def fit(self, texts: List[str], labels: List[str]) -> "SimpleNaiveBayesClassifier":
        self.class_counts = Counter(labels)
        self.token_counts_by_class = defaultdict(Counter)
        self.total_tokens_by_class = defaultdict(int)
        self.vocabulary = set()

        for text, label in zip(texts, labels):
            tokens = text.split()
            self.vocabulary.update(tokens)
            self.token_counts_by_class[label].update(tokens)
            self.total_tokens_by_class[label] += len(tokens)

        self.classes_ = sorted(self.class_counts)
        return self

    def predict_proba(self, text: str) -> Dict[str, float]:
        tokens = text.split()
        total_samples = sum(self.class_counts.values()) or 1
        vocabulary_size = max(len(self.vocabulary), 1)
        log_scores: Dict[str, float] = {}

        for label in self.classes_:
            log_prob = math.log(self.class_counts[label] / total_samples)
            total_tokens = self.total_tokens_by_class[label]
            token_counts = self.token_counts_by_class[label]

            for token in tokens:
                token_frequency = token_counts[token]
                log_prob += math.log((token_frequency + 1) / (total_tokens + vocabulary_size))

            log_scores[label] = log_prob

        max_score = max(log_scores.values()) if log_scores else 0.0
        exp_scores = {label: math.exp(score - max_score) for label, score in log_scores.items()}
        normalizer = sum(exp_scores.values()) or 1.0
        return {label: score / normalizer for label, score in exp_scores.items()}


class SchemeChatbot:
    def __init__(self, dataset_path: str):
        self.dataset_path = dataset_path
        self.df = self._load_dataset()
        self.row_id_to_index = {id(row): idx for idx, row in enumerate(self.df)}
        self.scheme_texts = [self._combined_scheme_text(row) for row in self.df]
        self.known_vocabulary = self._build_known_vocabulary()
        self.scheme_vectorizer = SimpleTfidfVectorizer().fit(self.scheme_texts)
        self.scheme_vectors = [self.scheme_vectorizer.transform(text) for text in self.scheme_texts]
        self.name_vectors = [
            self.scheme_vectorizer.transform(self.preprocess_text(row["Scheme_Name"], apply_spell_correction=False, expand_query=False))
            for row in self.df
        ]
        self.token_index = self._build_token_index()
        self.query_vector_cache: Dict[str, Dict[str, float]] = {}
        self.intent_model = self._train_intent_model()

    def _build_known_vocabulary(self) -> Set[str]:
        vocabulary: Set[str] = set()
        for row in self.df:
            row_tokens = self.preprocess_text(
                self._combined_scheme_text(row), apply_spell_correction=False, expand_query=False
            ).split()
            vocabulary.update(row_tokens)

        for keyword in CATEGORY_KEYWORDS + STATE_KEYWORDS:
            vocabulary.update(self.preprocess_text(keyword, apply_spell_correction=False, expand_query=False).split())

        return {token for token in vocabulary if token}

    def _levenshtein_distance(self, left: str, right: str) -> int:
        if left == right:
            return 0
        if not left:
            return len(right)
        if not right:
            return len(left)

        previous = list(range(len(right) + 1))
        for i, left_char in enumerate(left, start=1):
            current = [i]
            for j, right_char in enumerate(right, start=1):
                insert_cost = current[j - 1] + 1
                delete_cost = previous[j] + 1
                replace_cost = previous[j - 1] + (left_char != right_char)
                current.append(min(insert_cost, delete_cost, replace_cost))
            previous = current
        return previous[-1]

    def _correct_token(self, token: str) -> str:
        if token in self.known_vocabulary or len(token) <= 2:
            return token

        max_distance = 1 if len(token) <= 5 else 2
        best_match = token
        best_distance = max_distance + 1

        for candidate in self.known_vocabulary:
            if abs(len(candidate) - len(token)) > max_distance:
                continue
            distance = self._levenshtein_distance(token, candidate)
            if distance < best_distance:
                best_distance = distance
                best_match = candidate
                if distance == 1:
                    break

        return best_match if best_distance <= max_distance else token

    def _expand_tokens(self, tokens: List[str]) -> List[str]:
        expanded: List[str] = []
        seen: Set[str] = set()
        for token in tokens:
            for entry in [token] + QUERY_SYNONYMS.get(token, []):
                if entry and entry not in seen:
                    seen.add(entry)
                    expanded.append(entry)
        return expanded

    def _build_token_index(self) -> Dict[str, Set[int]]:
        index: Dict[str, Set[int]] = defaultdict(set)
        for idx, text in enumerate(self.scheme_texts):
            for token in set(self.preprocess_text(text, apply_spell_correction=False, expand_query=False).split()):
                index[token].add(idx)
        return index

    def _load_dataset(self) -> List[Dict[str, str]]:
        with open(self.dataset_path, newline="", encoding="utf-8") as file_handle:
            reader = csv.DictReader(file_handle)
            # Handle both "State" and "States" column names for compatibility
            fieldnames = reader.fieldnames or []
            has_state = "State" in fieldnames or "States" in fieldnames
            
            if not has_state:
                raise ValueError("Dataset must have 'State' or 'States' column")

            rows = []
            for row in reader:
                # Normalize column names for backward compatibility
                if "States" in row and "State" not in row:
                    row["State"] = row["States"]
                rows.append({key: (value or "") for key, value in row.items()})
            return rows

    def _combined_scheme_text(self, row: Dict[str, str]) -> str:
        return " ".join(
            [row["Scheme_Name"], row["Category"], row["Eligibility"], row["State"], row["Description"]]
        ).lower()

    def _extract_top_n(self, text: str, default: int = 3, maximum: int = 10) -> int:
        match = re.search(r"\b(?:top|show|give|list)\s+(\d{1,2})\b", text.lower())
        if not match:
            return default
        value = int(match.group(1))
        return max(1, min(value, maximum))

    def _parse_compare_request(self, text: str) -> Optional[CompareRequest]:
        lowered = text.strip().lower()
        pattern = r"^(?:compare\s+)?(.+?)\s+(?:vs\.?|versus|with)\s+(.+)$"
        match = re.match(pattern, lowered)
        if not match:
            return None
        left = match.group(1).strip()
        right = match.group(2).strip()
        if not left or not right:
            return None
        return CompareRequest(left=left, right=right)

    def preprocess_text(
        self,
        text: str,
        apply_spell_correction: bool = True,
        expand_query: bool = True,
    ) -> str:
        # Lowercase, remove punctuation, split into tokens, and drop common stopwords.
        cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", text.lower())
        tokens = [token for token in cleaned.split() if token and token not in STOPWORDS]
        tokens = [TOKEN_NORMALIZATION.get(token, token) for token in tokens]

        if apply_spell_correction and hasattr(self, "known_vocabulary"):
            tokens = [self._correct_token(token) for token in tokens]

        if expand_query:
            tokens = self._expand_tokens(tokens)

        return " ".join(tokens)

    def _training_examples(self) -> Tuple[List[str], List[str]]:
        examples = {
            "scheme_search": [
                "find schemes for farmers",
                "show me schemes for students",
                "suggest government schemes for women in Maharashtra",
                "what schemes are available for farmers in India",
            ],
            "eligibility_check": [
                "am i eligible for pm kisan",
                "check eligibility for this scheme",
                "who can apply for this benefit",
                "eligibility criteria for women schemes",
            ],
            "scheme_info": [
                "tell me about pm kisan",
                "give scheme details",
                "what are the benefits of ayushman bharat",
                "explain this government scheme",
            ],
        }
        texts: List[str] = []
        labels: List[str] = []
        for intent, phrases in examples.items():
            for phrase in phrases:
                texts.append(self.preprocess_text(phrase))
                labels.append(intent)
        return texts, labels

    def _train_intent_model(self) -> SimpleNaiveBayesClassifier:
        texts, labels = self._training_examples()
        model = SimpleNaiveBayesClassifier()
        model.fit(texts, labels)
        return model

    def predict_intent(self, text: str) -> Tuple[str, float]:
        processed = self.preprocess_text(text)
        probabilities = self.intent_model.predict_proba(processed)
        best_intent, confidence = max(probabilities.items(), key=lambda item: item[1])
        return best_intent, confidence

    def extract_entities(self, text: str) -> QueryEntities:
        lower_text = text.lower()
        category = None
        state = None

        for keyword in CATEGORY_KEYWORDS:
            if keyword in lower_text:
                category = keyword.split("/")[0].strip()
                break

        for keyword in STATE_KEYWORDS:
            if keyword in lower_text:
                state = keyword.title()
                break

        if category is None and "insurance" in lower_text:
            if any(hint in lower_text for hint in INSURANCE_AGRI_HINTS):
                category = "agriculture"
            else:
                category = "health"

        return QueryEntities(category=category, state=state)

    def _has_scheme_signal(self, text: str) -> bool:
        lower_text = text.lower()
        if any(hint in lower_text for hint in SCHEME_QUERY_HINTS):
            return True
        entities = self.extract_entities(text)
        return bool(entities.category or entities.state)

    def filter_schemes(self, category: Optional[str] = None, state: Optional[str] = None) -> List[Dict[str, str]]:
        filtered = list(self.df)
        if category:
            filtered = [row for row in filtered if category.lower() in row["Category"].lower()]
        if state and state.lower() not in {"all", "india"}:
            filtered = [
                row for row in filtered
                if row["State"].lower() == "all" or state.lower() in row["State"].lower()
            ]
        return filtered

    def filter_scheme_indices(self, category: Optional[str] = None, state: Optional[str] = None) -> List[int]:
        indices = list(range(len(self.df)))
        if category:
            category_value = category.lower()
            indices = [idx for idx in indices if category_value in self.df[idx]["Category"].lower()]
        if state and state.lower() not in {"all", "india"}:
            state_value = state.lower()
            indices = [
                idx for idx in indices
                if self.df[idx]["State"].lower() == "all" or state_value in self.df[idx]["State"].lower()
            ]
        return indices

    def _scheme_matches_name(self, query: str, row: Dict[str, str]) -> bool:
        query_tokens = set(self.preprocess_text(query).split())
        name_tokens = set(self.preprocess_text(row["Scheme_Name"], apply_spell_correction=False, expand_query=False).split())
        return bool(query_tokens & name_tokens)

    def _matched_terms(self, query: str, row: Dict[str, str], limit: int = 5) -> List[str]:
        query_tokens = set(self.preprocess_text(query).split())
        row_tokens = set(self.preprocess_text(self._combined_scheme_text(row), apply_spell_correction=False, expand_query=False).split())
        matched = sorted(query_tokens & row_tokens)
        return matched[:limit]

    def _format_scheme_response(self, row: Dict[str, str], query: str, include_category: bool = False) -> str:
        matched_terms = self._matched_terms(query, row)
        reason_line = f"Why this: matched terms -> {', '.join(matched_terms)}" if matched_terms else "Why this: semantic similarity match"

        parts = [f"Scheme: {row['Scheme_Name']}"]
        if include_category:
            parts.append(f"Category: {row['Category']}")
        parts.append(f"Eligibility: {row['Eligibility']}")
        parts.append(f"Benefits: {row['Description']}")
        parts.append(reason_line)
        return "\n".join(parts)

    def _get_query_vector(self, query: str) -> Dict[str, float]:
        processed = self.preprocess_text(query)
        if processed not in self.query_vector_cache:
            self.query_vector_cache[processed] = self.scheme_vectorizer.transform(processed)
        return self.query_vector_cache[processed]

    def _similarity_score_from_vectors(self, query_vector: Dict[str, float], scheme_vector: Dict[str, float]) -> float:
        if not query_vector or not scheme_vector:
            return 0.0

        dot_product = sum(query_vector.get(token, 0.0) * scheme_vector.get(token, 0.0) for token in query_vector)
        query_norm = math.sqrt(sum(weight * weight for weight in query_vector.values()))
        scheme_norm = math.sqrt(sum(weight * weight for weight in scheme_vector.values()))
        if query_norm == 0 or scheme_norm == 0:
            return 0.0
        return dot_product / (query_norm * scheme_norm)

    def _similarity_score(self, query: str, row: Dict[str, str]) -> float:
        query_vector = self._get_query_vector(query)
        row_index = self.row_id_to_index.get(id(row), 0)
        scheme_vector = self.scheme_vectors[row_index]
        if not query_vector or not scheme_vector:
            return 0.0
        return self._similarity_score_from_vectors(query_vector, scheme_vector)

    def _candidate_indices(self, query: str, allowed_indices: Optional[List[int]] = None) -> List[int]:
        tokens = set(self.preprocess_text(query).split())
        candidate_set: Set[int] = set()
        for token in tokens:
            candidate_set.update(self.token_index.get(token, set()))

        if allowed_indices is None:
            if not candidate_set:
                return list(range(len(self.df)))
            return list(candidate_set)

        allowed_set = set(allowed_indices)
        if not candidate_set:
            return allowed_indices
        return list(candidate_set & allowed_set)

    def _rank_by_indices(self, query: str, indices: List[int], top_n: int = 3) -> List[Dict[str, str]]:
        query_vector = self._get_query_vector(query)
        scored = []
        for idx in indices:
            score = self._similarity_score_from_vectors(query_vector, self.scheme_vectors[idx])
            scored.append((score, idx))
        scored.sort(reverse=True)
        return [self.df[idx] for _, idx in scored[:top_n]]

    def _best_scheme_match(self, text: str) -> Optional[Dict[str, str]]:
        candidate_indices = self._candidate_indices(text)
        if not candidate_indices:
            return None

        query_vector = self._get_query_vector(text)
        best_idx = None
        best_score = -1.0
        for idx in candidate_indices:
            name_score = self._similarity_score_from_vectors(query_vector, self.name_vectors[idx])
            full_score = self._similarity_score_from_vectors(query_vector, self.scheme_vectors[idx])
            score = (0.7 * name_score) + (0.3 * full_score)
            if score > best_score:
                best_score = score
                best_idx = idx

        if best_idx is None:
            return None
        return self.df[best_idx]

    def _best_scheme_match_with_score(self, text: str) -> Tuple[Optional[Dict[str, str]], float]:
        candidate_indices = self._candidate_indices(text)
        if not candidate_indices:
            return None, 0.0

        query_vector = self._get_query_vector(text)
        best_idx = None
        best_score = -1.0
        for idx in candidate_indices:
            name_score = self._similarity_score_from_vectors(query_vector, self.name_vectors[idx])
            full_score = self._similarity_score_from_vectors(query_vector, self.scheme_vectors[idx])
            score = (0.7 * name_score) + (0.3 * full_score)
            if score > best_score:
                best_score = score
                best_idx = idx

        if best_idx is None:
            return None, 0.0
        return self.df[best_idx], best_score

    def _compare_schemes_response(self, left_query: str, right_query: str) -> str:
        left_scheme = self._best_scheme_match(left_query)
        right_scheme = self._best_scheme_match(right_query)

        if not left_scheme or not right_scheme:
            return "I couldn't find both schemes to compare. Try full names like 'PM Kisan Yojana vs Ayushman Bharat'."

        left_block = self._format_scheme_response(left_scheme, left_query, include_category=True)
        right_block = self._format_scheme_response(right_scheme, right_query, include_category=True)
        return f"Scheme Comparison:\n\n1)\n{left_block}\n\n2)\n{right_block}"

    def _rank_schemes(self, query: str, schemes: List[Dict[str, str]]) -> List[Dict[str, str]]:
        return sorted(schemes, key=lambda row: self._similarity_score(query, row), reverse=True)

    def get_schemes_as_dataframe(self, user_input: str) -> Tuple[List[Dict[str, str]], str]:
        """
        Return matching schemes as structured data (list of dicts) instead of formatted text.
        Useful for table display in UI.
        Returns: (list of scheme dicts, intent type)
        """
        stripped = user_input.strip()
        if not stripped:
            return [], "error"

        normalized_query = self.preprocess_text(stripped)
        if not normalized_query:
            return [], "error"

        compare_request = self._parse_compare_request(stripped)
        if compare_request:
            left_scheme = self._best_scheme_match(compare_request.left)
            right_scheme = self._best_scheme_match(compare_request.right)
            schemes = []
            if left_scheme:
                schemes.append(left_scheme)
            if right_scheme:
                schemes.append(right_scheme)
            return schemes, "comparison"

        intent, confidence = self.predict_intent(normalized_query)
        best_match, best_score = self._best_scheme_match_with_score(normalized_query)
        if not self._has_scheme_signal(normalized_query) and best_score < 0.08:
            return (
                "I can help with government schemes, eligibility, benefits, or comparisons. "
                "Try asking about a scheme name, category like farmers or women, or a state."
            )

        if not self._has_scheme_signal(normalized_query) and confidence < 0.45:
            return [], "fallback"

        entities = self.extract_entities(normalized_query)
        filtered = self.filter_schemes(entities.category, entities.state)
        filtered_indices = self.filter_scheme_indices(entities.category, entities.state)
        top_n = self._extract_top_n(normalized_query)

        if not filtered:
            filtered = list(self.df)
            filtered_indices = list(range(len(self.df)))

        if intent == "scheme_info":
            best_rows = self._rank_by_indices(normalized_query, self._candidate_indices(normalized_query), top_n=1)
            if best_rows:
                return best_rows, intent
            return [], intent

        if intent == "eligibility_check":
            candidate_indices = self._candidate_indices(normalized_query, filtered_indices)
            top_rows = self._rank_by_indices(normalized_query, candidate_indices, top_n=top_n)
            return top_rows, intent

        candidate_indices = self._candidate_indices(normalized_query, filtered_indices)
        top_rows = self._rank_by_indices(normalized_query, candidate_indices, top_n=top_n)
        return top_rows, intent

    def generate_response(self, user_input: str) -> str:
        stripped = user_input.strip()
        if not stripped:
            return "Please enter a scheme-related question."

        normalized_query = self.preprocess_text(stripped)
        if not normalized_query:
            return "Please add more details such as category, state, or scheme name."

        compare_request = self._parse_compare_request(stripped)
        if compare_request:
            return self._compare_schemes_response(compare_request.left, compare_request.right)

        intent, confidence = self.predict_intent(normalized_query)
        entities = self.extract_entities(normalized_query)
        filtered = self.filter_schemes(entities.category, entities.state)
        filtered_indices = self.filter_scheme_indices(entities.category, entities.state)
        top_n = self._extract_top_n(normalized_query)

        # Fall back gracefully if the classifier is unsure or no direct match is found.
        if confidence < 0.35 and not filtered:
            return (
                "I couldn't understand that clearly. Try asking about a category like farmer, student, or women, "
                "and optionally mention a state."
            )

        if not filtered:
            filtered = list(self.df)
            filtered_indices = list(range(len(self.df)))

        best_match, best_score = self._best_scheme_match_with_score(normalized_query)
        if not self._has_scheme_signal(normalized_query) and best_score < 0.08:
            return (
                "I can help with government schemes, eligibility, benefits, or comparisons. "
                "Try asking about a scheme name, category like farmers or women, or a state."
            )

        if intent == "scheme_info":
            if best_match and best_score >= 0.08:
                return self._format_scheme_response(best_match, normalized_query, include_category=True)

        if intent == "eligibility_check":
            if not filtered:
                return "I couldn't find a matching scheme for that eligibility check. Try adding a category or state."

            candidate_indices = self._candidate_indices(normalized_query, filtered_indices)
            top_rows = self._rank_by_indices(normalized_query, candidate_indices, top_n=top_n)
            responses = []
            for row in top_rows:
                responses.append(self._format_scheme_response(row, normalized_query))
            return "Eligibility details for matching schemes:\n\n" + "\n\n".join(responses)

        candidate_indices = self._candidate_indices(normalized_query, filtered_indices)
        top_rows = self._rank_by_indices(normalized_query, candidate_indices, top_n=top_n)
        if not top_rows:
            return "No matching schemes were found. Try a different category or state."

        responses = []
        for row in top_rows:
            responses.append(self._format_scheme_response(row, normalized_query))

        header = "Here are some matching schemes:" if intent == "scheme_search" else "Relevant scheme information:"
        return header + "\n\n" + "\n\n".join(responses)

    def chat(self) -> None:
        print("Government Schemes Chatbot")
        print("Type 'exit' to quit. Ask about schemes, eligibility, or benefits.\n")
        while True:
            user_input = input("You: ").strip()
            if user_input.lower() in {"exit", "quit", "bye"}:
                print("Bot: Goodbye!")
                break
            print(f"Bot: {self.generate_response(user_input)}\n")


def build_chatbot(dataset_path: str = "data/schemes_large.csv") -> SchemeChatbot:
    return SchemeChatbot(dataset_path)
