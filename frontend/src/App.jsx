
import { useEffect, useState } from "react";
import "./App.css";

const STORAGE_KEY = "somasense_checkin_history";

function App() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [activePage, setActivePage] = useState("checkin");

  const [history, setHistory] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
    } catch {
      return [];
    }
  });

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(history));
  }, [history]);

  const categories = [
    "Headache",
    "Neck Stiffness",
    "Shoulder Tension",
    "Back Discomfort",
    "Low Energy",
    "General Fatigue",
  ];

  const formatCategory = (category) =>
    category
      .split("_")
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");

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
        throw new Error("Unable to get suggestions.");
      }

      const data = await response.json();

      if (data.status === "success") {
        setResult(data);

        const newRecord = {
          id: Date.now(),
          date: new Date().toISOString(),
          description: description.trim(),
          category: data.category,
          confidence: data.confidence,
        };

        setHistory((previousHistory) => [
          newRecord,
          ...previousHistory,
        ]);
      } else {
        setError(
          data.message || "Please describe your experience in more detail."
        );
      }
    } catch {
      setError(
        "Could not connect to the AI service. Please check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const totalCheckIns = history.length;

  const categoryCounts = categories.map((category) => {
    const key = category.toLowerCase().replaceAll(" ", "_");

    return {
      name: category,
      count: history.filter((record) => record.category === key).length,
    };
  });

  const mostCommonCategory = [...categoryCounts].sort(
    (a, b) => b.count - a.count
  )[0];

  const averageConfidence =
    totalCheckIns > 0
      ? (
          (history.reduce((sum, record) => sum + record.confidence, 0) /
            totalCheckIns) *
          100
        ).toFixed(2)
      : "0.00";

  const clearHistory = () => {
    if (window.confirm("Are you sure you want to clear all check-in history?")) {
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

        <nav className="main-navigation">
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
              <h1>Listen to your body.<br />Make mindful choices.</h1>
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
                  <p>Describe what you are experiencing in your own words.</p>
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
                    {loading ? "Analysing..." : "Get Suggestions"}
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
                  {["move", "reset", "nourish"].map((section) => (
                    <div className="recommendation-card" key={section}>
                      <h3>
                        {section.charAt(0).toUpperCase() + section.slice(1)}
                      </h3>
                      <ul>
                        {result.recommendations[section].map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </section>
            )}

            <section className="categories-section">
              <p className="eyebrow">WHAT WE FOCUS ON</p>
              <h2>Everyday wellness areas</h2>
              <p className="category-description">
                The application uses six predefined categories to organise
                user descriptions.
              </p>

              <div className="category-grid">
                {categories.map((category, index) => (
                  <div className="category-card" key={category}>
                    <span>0{index + 1}</span>
                    <h3>{category}</h3>
                  </div>
                ))}
              </div>
            </section>
          </>
        )}

        {activePage === "progress" && (
          <section className="progress-section">
            <p className="eyebrow">YOUR WELLNESS ACTIVITY</p>
            <h1>My Progress</h1>
            <p className="category-description">
              Review your previous check-ins and predicted wellness categories.
            </p>

            <div className="progress-summary">
              <div className="progress-card">
                <span>Total Check-ins</span>
                <h2>{totalCheckIns}</h2>
              </div>

              <div className="progress-card">
                <span>Most Common Category</span>
                <h2>
                  {totalCheckIns > 0 && mostCommonCategory.count > 0
                    ? mostCommonCategory.name
                    : "No data"}
                </h2>
              </div>

              <div className="progress-card">
                <span>Average Model Confidence</span>
                <h2>{averageConfidence}%</h2>
              </div>
            </div>

            <div className="progress-table-section">
              <div className="table-heading">
                <div>
                  <h2>Check-in History</h2>
                  <p>Your saved wellness check-in records.</p>
                </div>

                <button
                  className="clear-button"
                  onClick={clearHistory}
                  disabled={totalCheckIns === 0}
                >
                  Clear History
                </button>
              </div>

              {totalCheckIns === 0 ? (
                <div className="empty-history">
                  <h3>No check-ins yet</h3>
                  <p>
                    Complete your first wellness check-in to see your records
                    here.
                  </p>
                  <button onClick={() => setActivePage("checkin")}>
                    Start Check-in
                  </button>
                </div>
              ) : (
                <div className="table-wrapper">
                  <table className="progress-table">
                    <thead>
                      <tr>
                        <th>No.</th>
                        <th>Date and Time</th>
                        <th>Your Description</th>
                        <th>Predicted Category</th>
                        <th>Confidence</th>
                      </tr>
                    </thead>

                    <tbody>
                      {history.map((record, index) => (
                        <tr key={record.id}>
                          <td>{index + 1}</td>
                          <td>
                            {new Date(record.date).toLocaleString()}
                          </td>
                          <td className="description-cell">
                            {record.description}
                          </td>
                          <td>
                            <span className="category-tag">
                              {formatCategory(record.category)}
                            </span>
                          </td>
                          <td>
                            {(record.confidence * 100).toFixed(2)}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            <div className="category-statistics">
              <h2>Category Statistics</h2>
              <p>Number of check-ins in each wellness category.</p>

              <div className="statistics-table-wrapper">
                <table className="progress-table">
                  <thead>
                    <tr>
                      <th>Wellness Category</th>
                      <th>Number of Check-ins</th>
                      <th>Percentage</th>
                    </tr>
                  </thead>
                  <tbody>
                    {categoryCounts.map((category) => (
                      <tr key={category.name}>
                        <td>{category.name}</td>
                        <td>{category.count}</td>
                        <td>
                          {totalCheckIns > 0
                            ? ((category.count / totalCheckIns) * 100).toFixed(1)
                            : "0.0"}
                          %
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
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
