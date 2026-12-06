"use client";

import { useEffect, useState } from "react";
import { getQuizLeaderboard, type QuizLeaderboard } from "@/lib/api/study-sets";

export default function QuizLeaderboard({ studySetId }: { studySetId: number }) {
  const [data, setData] = useState<QuizLeaderboard | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [refresh, setRefresh] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    setData(null);
    getQuizLeaderboard(studySetId).then((result) => {
      if (active) setData(result);
    }).catch((reason) => {
      if (active) setError(reason instanceof Error ? reason.message : "Unable to load rankings.");
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [studySetId, refresh]);

  return (
    <section className="quiz-leaderboard outlined-card" aria-label="Quiz leaderboard" aria-busy={loading}>
      <div className="leaderboard-heading">
        <div>
          <h2>Quiz leaderboard</h2>
          <p>See how you and your friends are doing on this study set.</p>
        </div>
        <button type="button" className="pill-button light" disabled={loading} onClick={() => setRefresh((value) => value + 1)}>
          {loading ? "Loading..." : "Refresh rankings"}
        </button>
      </div>
      <p className="leaderboard-rules">Your best completed practice quiz counts. Higher accuracy ranks first; equal accuracy shares a rank. Quiz lengths and settings may differ. Challenge scores stay in Challenges.</p>
      {error && <p className="form-error" role="alert">{error} Use Refresh rankings to try again.</p>}
      {loading && <p role="status">Loading rankings...</p>}
      {data && (data.entries.length === 0 ? (
        <p className="leaderboard-empty">No scores yet. Complete a practice quiz to take the first spot, then invite your friends using the sharing code.</p>
      ) : (
        <div className="leaderboard-scroll" role="region" aria-label="Rankings table" tabIndex={0}>
          <table className="leaderboard-table">
            <caption>{data.participant_count} {data.participant_count === 1 ? "learner ranked" : "learners ranked"}</caption>
            <thead><tr><th scope="col">Rank</th><th scope="col">Learner</th><th scope="col">Best score</th><th scope="col">Completed quizzes</th></tr></thead>
            <tbody>
              {data.entries.map((entry) => (
                <tr key={entry.username} className={entry.is_me ? "leaderboard-me" : undefined}>
                  <td><span className={entry.rank === 1 ? "badge yellow" : "badge light"}>#{entry.rank}</span></td>
                  <th scope="row">{entry.username} {entry.is_me && <span className="badge mint">You</span>}</th>
                  <td><strong>{entry.score_percent}%</strong><small>{entry.correct_count}/{entry.total_count} correct</small></td>
                  <td>{entry.completed_attempts}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ))}
    </section>
  );
}
