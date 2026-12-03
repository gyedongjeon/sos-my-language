"""The way back from a saved word to the sentence of the video it was saved from."""

from app.db import get_connection, init_db
from tests.test_shadowing import saved  # noqa: F401
from tests.test_word_lookup import CORTEX, SENTENCE, model  # noqa: F401


def save(client, line, word="want", sentence=None):
    body = {"word": word, "sentence": sentence or line["text"]}
    response = client.post("/api/words", json=body if line is None else {**body, "line": line["id"]})
    assert response.status_code == 201, response.text
    return response.json()


def place(word):
    return {key: word[key] for key in ("line", "video", "video_title", "position", "start")}


NOWHERE = {"line": None, "video": None, "video_title": None, "position": None, "start": None}


def test_a_word_saved_from_a_video_leads_back_to_its_sentence(client, model, saved):
    video = saved[0]
    line = video["lines"][2]
    word = save(client, line)
    expected = {"line": line["id"], "video": video["id"], "video_title": "Commencement address", "position": 2, "start": 8.0}
    assert place(word) == expected
    assert [place(w) for w in client.get("/api/words").json()] == [expected]


def test_a_word_saved_elsewhere_leads_to_no_video(client, model, saved):
    assert place(save(client, None, "cortex", SENTENCE)) == NOWHERE


def test_a_word_saved_again_without_its_video_keeps_the_way_back(client, model, saved):
    line = saved[0]["lines"][2]
    first = save(client, line)
    assert place(save(client, None, sentence=line["text"])) == place(first)


def test_a_word_outlives_its_video_without_a_link_to_it(client, model, saved):
    save(client, saved[0]["lines"][2])
    assert client.delete(f"/api/videos/{saved[0]['id']}").status_code == 204
    (word,) = client.get("/api/words").json()
    assert place(word) == NOWHERE
    assert word["meaning"] == CORTEX["meaning"]


def test_a_word_is_saved_without_a_link_when_its_sentence_is_gone(client, model, saved):
    line = saved[0]["lines"][2]
    client.delete(f"/api/videos/{saved[0]['id']}")
    assert place(save(client, line)) == NOWHERE


def test_a_word_does_not_lead_to_a_video_of_another_language(client, model, saved):
    client.put("/api/language", json={"language": "de"})
    assert place(save(client, saved[0]["lines"][2])) == NOWHERE


def test_a_word_does_not_lead_to_a_sentence_it_is_not_in(client, model, saved):
    assert place(save(client, saved[0]["lines"][0], "cortex", SENTENCE)) == NOWHERE


def without_lines():
    """Puts the list of words back to what it was before words knew their video."""
    with get_connection() as conn:
        conn.execute("ALTER TABLE saved_words DROP COLUMN line")


def test_words_saved_before_find_the_sentence_they_were_saved_from(client, model, saved):
    save(client, None, sentence=saved[0]["lines"][2]["text"])
    save(client, None, "cortex", SENTENCE)
    without_lines()
    init_db()
    init_db()
    newest, oldest = client.get("/api/words").json()
    assert place(newest) == NOWHERE
    assert (oldest["video"], oldest["position"]) == (saved[0]["id"], 2)


def test_a_sentence_said_in_two_videos_does_not_tell_where_a_word_is_from(client, model, saved):
    with get_connection() as conn:
        conn.execute("UPDATE video_lines SET text = ? WHERE id = ?", (saved[0]["lines"][2]["text"], saved[1]["lines"][0]["id"]))
    save(client, None, sentence=saved[0]["lines"][2]["text"])
    without_lines()
    init_db()
    assert place(client.get("/api/words").json()[0]) == NOWHERE
