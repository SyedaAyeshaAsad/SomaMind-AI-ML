
import { useEffect, useState } from "react";
import "./App.css";

const STORAGE_KEY = "somasense_checkin_history";

const categories = [
  "headache",
  "neck_stiffness",
  "shoulder_tension",
  "back_discomfort",
  "low_energy",
  "general_fatigue",
];

const formatCategory = (category) =>
  category
    .split("_")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");

function loadHistory() {
  try {
    const savedHistory = localStorage.getItem(STORAGE_KEY);
    return savedHistory ? JSON.parse(savedHistory) : [];
  } catch {
    return [];
  }
}

function App() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activePage, setActivePage] = useState("checkin");
  const [history, setHistory] = useState(loadHistory);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
  }, [history]);

  const handleCheckIn = async (event) => {
    event.preventDefault();

    if (!description.trim()) {
      setError("Please describe how you are feeling.");
      setResult(null);
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ text: description }),
      });

      if (!response.ok) {
        throw new Error("Unable to get suggestions. Please try again.");
      }

      const data = await response.json();

      if (data.status === "success") {
        setResult(data);

        const newEntry = {
          id: `${Date.now()}-${Math.random()}`,
          description: description.trim(),
          category: data.category,
          confidence: data.confidence,
          date: new Date().toISOString(),
        };

        setHistory((previousHistory) => [
          newEntry,
          ...previousHistory,
        ]);
      } else {
        setError(
          data.message ||
          "Please describe your experience in more detail."
        );
      }
    } catch (err) {
      setError(
        "Could not connect to the AI service. Please check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const totalCheckIns = history.length;

  const categoryCounts = categories.map((category) => ({
    category,
    count: history.filter(
      (entry) => entry.category === category
    ).length,
  }));

  const mostCommonCategory = [...categoryCounts]
    .sort((a, b) => b.count - a.count)[0];

  const handleClearHistory = () => {
    if (window.confirm("Are you sure you want to clear your check-in history?")) {
      setHistory([]);
    }
  };

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon">S</div>
          <div>
            <h2>SomaSense AI</h2>
            <p>Smarter choices, tailored to you</p>
          </div>
        </div>

        <nav className="main-nav">
          <button
            className={activePage === "checkin" ? "nav-button active" : "nav-button"}
            onClick={() => setActivePage("checkin")}
          >
            Check-in
          </button>

          <button
            className={activePage === "progress" ? "nav-button active" : "nav-button"}
            onClick={() => setActivePage("progress")}
          >
            My Progress
          </button>
        </nav>

        <span className="prototype-label">AI Wellness Prototype</span>
      </header>

      <main className="container">
        {activePage === "checkin" && (
          <>
            <section className="hero">
              <p className="eyebrow">YOUR DAILY WELLNESS COMPANION</p>
              <h1>
                Listen to your body.
                <br />
                Make mindful choices.
              </h1>
              <p className="hero-description">
                Take a moment to understand how you feel.
                Get simple wellness suggestions to support
                your everyday routine.
              </p>
            </section>

            <section className="checkin-card">
              <div className="section-heading">
                <span className="step-number">01</span>
                <div>
                  <h2>How are you feeling today?</h2>
                  <p>
                    Describe what you are experiencing in your own words.
                  </p>
                </div>
              </div>

              <form onSubmit={handleCheckIn}>
                <textarea
                  value={description}
                  onChange={(event) => {
                    setDescription(event.target.value);
                    setResult(null);
                    setError("");
                  }}
                  placeholder="For example: My neck feels stiff after sitting at my desk for several hours..."
                  rows="5"
                />

                <div className="form-footer">
                  <span>Share as much or as little as you like.</span>
                  <button type="submit" disabled={loading}>
                    {loading ? "Analysing..." : "Get Suggestions →"}
                  </button>
                </div>
              </form>
            </section>

            {error && (
              <div className="result-notice">
                <span>Message</span>
                <p>{error}</p>
              </div>
            )}

            {result && (
              <section className="results-section">
                <div className="result-notice">
                  <span>AI model result</span>
                  <p>
                    Your description was analysed by the trained machine
                    learning model.
                  </p>
                </div>

                <div className="result-card">
                  <p className="eyebrow">PREDICTED WELLNESS CATEGORY</p>
                  <h2>{formatCategory(result.category)}</h2>
                  <p>
                    Model confidence: {(result.confidence * 100).toFixed(2)}%
                  </p>
                  <p>{result.message}</p>
                </div>

                <h2 className="recommendation-title">
                  Small steps for your well-being
                </h2>

                <div className="recommendation-grid">
                  <div className="recommendation-card">
                    <span className="recommendation-icon">↗</span>
                    <h3>Move</h3>
                    <ul>
                      {result.recommendations.move.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="recommendation-card">
                    <span className="recommendation-icon">◎</span>
                    <h3>Reset</h3>
                    <ul>
                      {result.recommendations.reset.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>

                  <div className="recommendation-card">
                    <span className="recommendation-icon">♡</span>
                    <h3>Nourish</h3>
                    <ul>
                      {result.recommendations.nourish.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </section>
            )}

            <section className="categories-section">
              <p className="eyebrow">WHAT WE FOCUS ON</p>
              <h2>Everyday wellness areas</h2>
              <p className="category-description">
                The application uses six predefined categories
                to organise user descriptions.
              </p>

              <div className="category-grid">
                {categories.map((category, index) => (
                  <div className="category-card" key={category}>
                    <span>0{index + 1}</span>
                    <h3>{formatCategory(category)}</h3>
                  </div>
                ))}
              </div>
            </section>
          </>
        )}

        {activePage === "progress" && (
          <section className="progress-page">
            <div className="progress-heading">
              <p className="eyebrow">YOUR WELLNESS ACTIVITY</p>
              <h1>My Progress</h1>
              <p>
                Review your check-ins and see which wellness categories
                appear most often in your history.
              </p>
            </div>

            <div className="progress-summary">
              <div className="progress-card">
                <span>Total Check-ins</span>
                <h2>{totalCheckIns}</h2>
                <p>Successful check-ins saved</p>
              </div>

              <div className="progress-card">
                <span>Most Common Category</span>
                <h2>
                  {totalCheckIns > 0 && mostCommonCategory.count > 0
                    ? formatCategory(mostCommonCategory.category)
                    : "No data yet"}
                </h2>
                <p>
                  {totalCheckIns > 0 && mostCommonCategory.count > 0
                    ? `${mostCommonCategory.count} check-in(s)`
                    : "Complete a check-in to get started"}
                </p>
              </div>
            </div>

            <div className="progress-panel">
              <h2>Category Statistics</h2>
              <p className="panel-description">
                Number of times each category appeared in your check-ins.
              </p>

              {categoryCounts.map(({ category, count }) => (
                <div className="stat-row" key={category}>
                  <div className="stat-label">
                    <span>{formatCategory(category)}</span>
                    <span>{count}</span>
                  </div>
                  <div className="stat-bar">
                    <div
                      className="stat-fill"
                      style={{
                        width: totalCheckIns > 0
                          ? `${(count / totalCheckIns) * 100}%`
                          : "0%",
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <div className="progress-panel">
              <div className="history-heading">
                <div>
                  <h2>Recent Check-ins</h2>
                  <p className="panel-description">
                    Your saved check-in history.
                  </p>
                </div>

                {totalCheckIns > 0 && (
                  <button
                    className="clear-history-button"
                    onClick={handleClearHistory}
                  >
                    Clear History
                  </button>
                )}
              </div>

              {totalCheckIns === 0 ? (
                <div className="empty-history">
                  <h3>No check-ins yet</h3>
                  <p>
                    Complete your first wellness check-in to see your
                    progress here.
                  </p>
                  <button onClick={() => setActivePage("checkin")}>
                    Start a Check-in
                  </button>
                </div>
              ) : (
                <div className="history-list">
                  {history.map((entry) => (
                    <div className="history-item" key={entry.id}>
                      <div>
                        <h3>{formatCategory(entry.category)}</h3>
                        <p>{entry.description}</p>
                        <span>
                          {new Date(entry.date).toLocaleString()}
                        </span>
                      </div>
                      <strong>
                        {(entry.confidence * 100).toFixed(2)}%
                      </strong>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>
        )}

        <footer>
          <p>
            SomaSense AI is an educational wellness support prototype.
            It does not provide medical diagnosis or treatment.
          </p>
        </footer>
      </main>
    </div>
  );
}

export default App;
