<div align="center">

# HireFlow

### Experiment. Measure. Improve.

**Smarter Recruitment Through Feature Flags and A/B Experimentation**

[![CI](https://github.com/GadeAmeesha/HireFlow/actions/workflows/ci.yml/badge.svg)](https://github.com/GadeAmeesha/HireFlow/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-blue)
![Flask](https://img.shields.io/badge/Flask-Backend-black)
![Flagsmith](https://img.shields.io/badge/Flagsmith-Experimentation-purple)
![Coverage](https://img.shields.io/badge/Coverage-98.51%25-brightgreen)
![Checks](https://img.shields.io/badge/Checks-173%20Passed-brightgreen)
![Playwright](https://img.shields.io/badge/Playwright-32%20Passed-green)

**Toggle Wars - Flagsmith Experimentation Hackathon**

</div>

---

## Project Overview

HireFlow is a recruitment platform that integrates Flagsmith
feature flags and A/B experimentation to evaluate whether
simplifying job application forms improves candidate conversion.

## Problem Statement

Lengthy application forms may increase candidate friction
and application abandonment.

HireFlow addresses this problem through measurable
experimentation rather than assumptions.

## Application Variants

| Field | Control A | Short Form B |
|---|---|---|
| Full Name | Yes | Yes |
| Email | Yes | Yes |
| Phone | Yes | No |
| Qualification | Yes | No |
| Experience | Yes | No |
| Skills | Yes | Yes |
| Total Fields | 6 | 3 |

The short-form variant reduces application fields by 50%.

## Experiment Configuration

| Parameter | Value |
|---|---|
| Experiment | HireFlow Application Form Optimization |
| Feature Flag | application_form_variant |
| Control | control |
| Treatment | short_form |
| Traffic Allocation | 50/50 |
| Primary Metric | Application Completion Rate |
| Metric Type | Occurrence |
| Conversion Event | application_submitted |
| Desired Direction | Higher is better |
| Target Relative Uplift | 15% |
| Planned Evaluation Window | 48 hours |

### Hypothesis

Reducing application fields from six to three will increase
application completion rates by at least 15% relative
to the control variant.

This is a hypothesis, not a demonstrated experiment result.

## Key Features

- Recruitment landing page
- Job-specific application forms
- Flagsmith feature flag integration
- A/B experiment variant assignment
- Anonymous experiment identities
- Exposure tracking
- Conversion event reporting
- Application reference generation
- Application status tracking
- Duplicate application prevention
- SQLite database persistence
- Experiment analytics dashboard
- Relative conversion uplift calculation
- Responsive user interface
- Custom error handling
- CSRF protection
- Request rate limiting
- Automated testing and CI

## System Architecture

```mermaid
flowchart TD
    U[Candidate] --> F[Flask Application]
    F --> FS[Flagsmith SDK]
    FS --> V{Experiment Variant}
    V --> A[Control - 6 Fields]
    V --> B[Short Form - 3 Fields]
    A --> S[Application Submission]
    B --> S
    S --> VAL[Validation and Security]
    VAL --> DB[(SQLite Database)]
    DB --> E[Conversion Event]
    E --> FS
    DB --> AN[Analytics Dashboard]
    DB --> TR[Application Tracking]
```

## Flagsmith Integration

HireFlow uses the Flagsmith Python SDK to evaluate the
application_form_variant feature flag for an experiment identity.

The assigned variant determines which application form
is displayed to the candidate.

Following successful application submission, HireFlow
reports the application_submitted conversion event.

Local exposure and submission records support
application-level conversion analytics.

Automated tests use mocked Flagsmith responses and
isolated databases to avoid affecting live metrics.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Experimentation | Flagsmith |
| Backend Testing | Pytest, Pytest-Cov |
| API Testing | Postman |
| UI Automation | Playwright |
| Test Reports | Pytest-HTML |
| CI | GitHub Actions |
| Security | Flask-WTF, Flask-Limiter |

## Testing Results

| Test Suite | Total | Passed | Failed |
|---|---:|---:|---:|
| Backend Pytest | 87 | 87 | 0 |
| Postman Assertions | 54 | 54 | 0 |
| Playwright Smoke | 10 | 10 | 0 |
| Playwright Functional | 6 | 6 | 0 |
| Playwright Tracking | 6 | 6 | 0 |
| Playwright Short Form | 10 | 10 | 0 |
| Total Checks | 173 | 173 | 0 |

Results represent the latest recorded successful
runs of each suite.

### Quality Metrics

- Backend statement coverage: 98.51%
- Minimum CI coverage requirement: 95%
- Playwright browser tests: 32
- Latest recorded pass rate: 100%
- Form field reduction: 50%
- Postman local average response time: 61 ms

## Testing Evidence

### GitHub Actions

All three CI jobs completed successfully.

![GitHub Actions](docs/screenshots/github-ci-results.png)

### Postman API Testing

![Postman](docs/screenshots/postman-collection-results.png)

### Playwright Smoke Testing

![Smoke](docs/screenshots/playwright/smoke-test-results.png)

### Playwright Functional Testing

![Functional](docs/screenshots/playwright/functional-test-results.png)

### Application Tracking Testing

![Tracking](docs/screenshots/playwright/tracking-test-results.png)

### Short Form Testing

![Short Form](docs/screenshots/playwright/short-form-test-results.png)

Detailed documentation:
[Software Testing Report](docs/testing-report.md)

## Getting Started

### Clone Repository

```bash
git clone https://github.com/GadeAmeesha/HireFlow.git
cd HireFlow
```

### Create Virtual Environment

```bash
python -m venv venv
```

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Environment Configuration

Copy .env.example to .env.

Configure your own Flagsmith environment key and
Flask secret key.

Never commit actual credentials.

### Start Application

```bash
python app.py
```

Open http://127.0.0.1:5000

The Flask development server is for local development,
not production deployment.

## Application Routes

| Method | Route | Purpose |
|---|---|---|
| GET | / | Homepage |
| GET | /apply | Application form |
| POST | /submit | Submit application |
| GET | /success | Submission confirmation |
| GET, POST | /track | Application tracking |
| GET | /analytics | Experiment analytics |
| GET | /health | Health check |

## Running Automated Tests

### Install Development Dependencies

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
```

### Backend Tests

```bash
python -m pytest tests/ --ignore=tests/ui --cov=app --cov-fail-under=95
```

### Control Variant UI Tests

Start the isolated server in PowerShell:

```powershell
$env:HIREFLOW_TEST_VARIANT = "control"
python run_test_server.py
```

In another terminal:

```bash
python -m pytest tests/ui/test_smoke_ui.py tests/ui/test_functional_ui.py tests/ui/test_tracking_ui.py --browser chromium -v
```

### Short Form UI Tests

Stop the previous server before starting:

```powershell
$env:HIREFLOW_TEST_VARIANT = "short_form"
python run_test_server.py
```

In another terminal:

```bash
python -m pytest tests/ui/test_short_form_ui.py --browser chromium -v
```

## Continuous Integration

GitHub Actions automatically executes:

- Backend automated tests
- Minimum 95% coverage validation
- Control variant UI tests
- Short-form variant UI tests
- Dependency compatibility checks
- Test report artifact generation

## Security

- CSRF protection
- Input validation
- Parameterized SQL queries
- Request rate limiting
- HTTP-only session cookies
- SameSite cookie configuration
- Configurable secure cookies
- Request size restrictions
- Security response headers
- Environment-based secret management

These controls do not constitute a complete
production security audit.

## Experiment Status and Limitations

- Both experiment variants have been functionally validated.
- Real-user conversion improvement is not established.
- Early experiment metrics include development activity.
- Mock tests do not establish statistical significance.
- Local response times are not production benchmarks.
- Browser automation currently covers Chromium.
- Production deployment requires separate verification.

## Future Enhancements

- Recruiter administration dashboard
- Candidate authentication
- Resume upload and parsing
- Email notifications
- PostgreSQL integration
- Advanced experiment segmentation
- Larger real-user experiment evaluation

## Developer

**Gade Ameesha**

Software Development and Quality Assurance

- [GitHub](https://github.com/GadeAmeesha)
- [LinkedIn](https://www.linkedin.com/in/gade-ameesha/)

---

<div align="center">

**HireFlow - Experiment. Measure. Improve.**

Built with Python, Flask and Flagsmith.

</div>

## Application Screenshots

### HireFlow Homepage

![HireFlow Homepage](docs/screenshots/application/homepage.png)

### A/B Experiment - Application Form Comparison

| Control - 6 Fields | Short Form - 3 Fields |
|:---:|:---:|
| ![Control Form](docs/screenshots/application/control-form.png) | ![Short Form](docs/screenshots/application/short-form.png) |

The short-form variant reduces the number of application
fields from six to three, a 50% reduction in form fields.

### Successful Application Submission

![Application Success](docs/screenshots/application/success.png)

### Application Status Tracking

![Application Tracking](docs/screenshots/application/tracking.png)

### Analytics Dashboard

![Analytics Dashboard](docs/screenshots/application/analytics.png)

Application screenshots demonstrate local functionality
using isolated test data.

---

## Flagsmith Experiment Evidence

### Feature Flag Configuration

![Feature Flag](docs/screenshots/flagsmith/feature-flag.png)

### Multivariate Feature Flag

![Variant Configuration](docs/screenshots/flagsmith/variant-config.png)

### Experiment Configuration

![Experiment Configuration](docs/screenshots/flagsmith/experiment-config.png)

### Conversion Metric Configuration

![Metric Configuration](docs/screenshots/flagsmith/metric-config.png)

### Experiment Results

![Experiment Results](docs/screenshots/flagsmith/experiment-results.png)

### Statistical Analysis

![Experiment Analysis](docs/screenshots/flagsmith/experiment-analysis.png)

### Conversion Graph

![Conversion Graph](docs/screenshots/flagsmith/conversion-graph.png)

### Exposure Graph

![Exposure Graph](docs/screenshots/flagsmith/exposure-graph.png)

### Initial Experiment Observations

| Metric | Control | Short Form |
|---|---:|---:|
| Experiment allocation | 50% | 50% |
| Observed exposures | 1 | 1 |
| Observed conversions | 1 | 1 |
| Observed occurrence rate | 100% | 100% |

**Experiment status:** Running and collecting data.

**Snapshot date:** November 28, 2026.

These preliminary observations include development testing
activity and do not establish statistical significance.
No winning variant or validated conversion uplift has
been established. Additional independent user traffic
is required to evaluate the experiment hypothesis.

---

## Live Deployment

HireFlow is deployed on Render as a publicly accessible
demonstration application.

### Live Demo

- **Application:** [Open HireFlow](https://hireflow-xnxy.onrender.com)
- **Analytics:** [Experiment Dashboard](https://hireflow-xnxy.onrender.com/analytics)
- **Application Tracking:** [Track Application](https://hireflow-xnxy.onrender.com/track)
- **Health Check:** [Service Health](https://hireflow-xnxy.onrender.com/health)

> This is a demonstration application. Please use fictional
> candidate details instead of real personal information.

### Deployment Configuration

| Parameter | Configuration |
|---|---|
| Hosting platform | Render |
| Runtime | Python 3.13.7 |
| Application server | Gunicorn |
| Framework | Flask |
| Region | Singapore |
| Database | SQLite |
| Deployment branch | main |
| Hosting plan | Free |
| Auto deployment | On Commit |
| Health check | /health |
| First deployment | November 28, 2026 |

### Deployment Evidence

![Render Deployment](docs/screenshots/deployment/render-deployment.png)

### Live Application Homepage

![Live Homepage](docs/screenshots/deployment/live-homepage.png)

### Live A/B Form Variants

| Control - 6 Fields | Short Form - 3 Fields |
|:---:|:---:|
| ![Live Control](docs/screenshots/deployment/live-control-form.png) | ![Live Short Form](docs/screenshots/deployment/live-short-form.png) |

### Successful Live Submission

![Live Submission](docs/screenshots/deployment/live-submission.png)

### Live Application Tracking

![Live Tracking](docs/screenshots/deployment/live-tracking.png)

---

## Live Experiment Monitoring

HireFlow records application form exposures and successful
submissions to calculate variant-level completion rates.

### Live Analytics Dashboard

![Live Analytics](docs/screenshots/deployment/live-analytics.png)

### Variant Performance

![Live Variant Performance](docs/screenshots/deployment/live-variant-performance.png)

### Deployment Testing Observations

| Metric | Control | Short Form |
|---|---:|---:|
| Form fields | 6 | 3 |
| Unique visitors | 2 | 2 |
| Unique conversions | 1 | 2 |
| Completion rate | 50% | 100% |

| Overall Metric | Observed Value |
|---|---:|
| Unique form visitors | 4 |
| Unique conversions | 3 |
| Overall completion rate | 75% |
| Absolute improvement | 50 percentage points |
| Observed relative uplift | 100% |
| Reduction in form fields | 50% |

### Relative Uplift Calculation

Relative uplift = ((Short Form Rate - Control Rate) / Control Rate) x 100

Observed relative uplift = ((100 - 50) / 50) x 100 = 100%

These observations are based on a small demonstration
testing sample. They are not statistically significant
evidence of improved real-world conversion rates.

---

## Updated Flagsmith Experiment Results

### Experiment Status and Configuration

![Live Flagsmith Results](docs/screenshots/deployment/live-flagsmith-results.png)

### Experiment Analysis

![Live Flagsmith Analysis](docs/screenshots/deployment/live-flagsmith-analysis.png)

### Conversion and Enrollment Graphs

![Live Flagsmith Graphs](docs/screenshots/deployment/live-flagsmith-graphs.png)

### Latest Flagsmith Observations

| Metric | Control | Short Form |
|---|---:|---:|
| Configured allocation | 50% | 50% |
| Exposures | 3 | 3 |
| Conversions | 2 | 3 |
| Occurrence rate | 66.7% | 100% |

- Total enrolled identities: 6
- Total observed conversions: 5
- Experiment status: Running and collecting data
- Winning variation: Not determined
- Statistical significance: Not established
- Snapshot date: November 28, 2026

### Understanding the Two Dashboards

The deployed HireFlow analytics dashboard uses records
stored in its own SQLite database.

The Flagsmith experiment dashboard includes earlier
development testing activity as well as deployment
testing activity recorded in the configured Flagsmith
Development environment.

Consequently, the two dashboards have different
sample sizes and observed completion rates.

The experiment demonstrates successful feature flag
evaluation, variant assignment, exposure tracking,
conversion event reporting and analytics calculation.

Additional independent user traffic is required before
drawing conclusions about the experiment hypothesis.

---

## Deployment Validation

| Validation | Result |
|---|---|
| Render build and deployment | Passed |
| HTTP health check | Passed |
| Live homepage | Passed |
| Control form rendering | Passed |
| Short form rendering | Passed |
| Application submission | Passed |
| Application tracking | Passed |
| Analytics calculation | Passed |
| Flagsmith experiment event reporting | Passed |
| Backend regression tests | 87 passed |

---

## Deployment Limitations

- Render free instances may spin down during inactivity.
- Initial requests may experience cold-start delays.
- SQLite storage is ephemeral on the free hosting plan.
- Application records may be lost during restarts or redeployments.
- The in-memory rate limiter is intended for the current
  single-worker demonstration deployment.
- Experiment observations include controlled testing activity.
- The current sample size is insufficient to establish
  statistical significance.
- Persistent database storage and additional security
  hardening are recommended before real-world recruitment use.

---

<div align="center">

**HireFlow - Experiment. Measure. Improve.**

Developed, tested and deployed using Python, Flask and Flagsmith.

</div>

---

## Demo Video

Watch the complete HireFlow hackathon demonstration, including:

- Live application walkthrough
- Six-field and three-field form variations
- Application submission and status tracking
- Flagsmith A/B experimentation
- Experiment analytics and testing evidence

[Watch HireFlow Demo Video](https://drive.google.com/file/d/1xDbtWlqbW2Ka3GBqVYJ1WzzlvLFpL3Uw/view?usp=sharing)

[Explore Live Application](https://hireflow-xnxy.onrender.com/)
