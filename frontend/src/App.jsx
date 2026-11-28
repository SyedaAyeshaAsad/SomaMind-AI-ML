
import { useState } from "react";
import "./App.css";

function App() {
  const [description, setDescription] = useState("");
  const [showResults, setShowResults] = useState(false);

  const handleCheckIn = (event) => {
    event.preventDefault();

    if (description.trim() === "") {
      return;
    }

    setShowResults(true);
  };

  const categories = [
    "Headache",
    "Neck Stiffness",
    "Shoulder Tension",
    "Back Discomfort",
    "Low Energy",
    "General Fatigue",
  ];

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
                setShowResults(false);
              }}
              placeholder="For example: My neck feels stiff after sitting at my desk for several hours..."
              rows="5"
            />

            <div className="form-footer">
              <span>Share as much or as little as you like.</span>
              <button type="submit">Get Suggestions →</button>
            </div>
          </form>
        </section>

        {showResults && (
          <section className="results-section">
            <div className="result-notice">
              <span>Sample result</span>
              <p>
                This is a temporary demonstration.
                The trained ML model will generate actual predictions later.
              </p>
            </div>

            <div className="result-card">
              <p className="eyebrow">DEMO WELLNESS CATEGORY</p>
              <h2>Neck Stiffness</h2>
              <p>
                Your description has been submitted.
                This example result is fixed and is not an ML prediction.
              </p>
            </div>

            <h2 className="recommendation-title">
              Small steps for your well-being
            </h2>

            <div className="recommendation-grid">
              <div className="recommendation-card">
                <span className="recommendation-icon">↗</span>
                <h3>Move</h3>
                <p>Take a short movement break and gently move your neck within a comfortable range.</p>
              </div>

              <div className="recommendation-card">
                <span className="recommendation-icon">◎</span>
                <h3>Reset</h3>
                <p>Step away from your screen and take a few slow, relaxed breaths.</p>
              </div>

              <div className="recommendation-card">
                <span className="recommendation-icon">♡</span>
                <h3>Nourish</h3>
                <p>Take a moment to drink some water and check your hydration.</p>
              </div>
            </div>
          </section>
        )}

        <section className="categories-section">
          <p className="eyebrow">WHAT WE FOCUS ON</p>
          <h2>Everyday wellness areas</h2>
          <p className="category-description">
            The application will use these six predefined categories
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
