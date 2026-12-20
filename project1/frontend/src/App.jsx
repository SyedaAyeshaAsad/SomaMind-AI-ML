
import { useState } from "react";
import "./App.css";

function App() {
  const [description, setDescription] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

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
      } else {
        setError(data.message || "Please describe your experience in more detail.");
      }
    } catch (err) {
      setError(
        "Could not connect to the AI service. Please check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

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

        <span className="prototype-label">AI Wellness Prototype</span>
      </header>

      <main className="container">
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
                Your description was analysed by the trained machine learning
                model.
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
                <h3>{category}</h3>
              </div>
            ))}
          </div>
        </section>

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
