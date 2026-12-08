# Scenario

The data team at Waze is more than halfway through their project for developing a machine learning model to predict user churn. Earlier, you completed a project proposal, used Python to explore and analyze Waze’s user data, created data visualizations, and conducted a hypothesis test. Now, leadership wants your team to build a regression model to predict user churn based on a variety of variables.

You check your inbox and discover a new email from Ursula Sayo, the Operations Manager at Waze. Ursula asks your team about the details of the regression model. You also notice two follow-up emails from your supervisor, May Santner. The first email is a response to Ursula, and says that the team will build a binomial logistic regression model. In her second email, May asks you to help build the model and prepare an executive summary to share your results.

> **Note:** Team member names used in this workplace scenario are fictional and are not representative of Waze.

---

## Emails

### Email from Ursula Sayo, Operations Manager

> **Subject:** Details on Regression Model  
> **From:** "Ursula Sayo," `Ursula@waze`  
> **Cc:** "Harriet Hadzic," `Harriet@waze`; "Chidi Ga," `Chidi@waze`; "Sylvester Esperanza," `Sylvester@Waze`; "May Santner," `May@waze`
>
> Hello data team,
>
> I really appreciate your work, and thanks for the explanation of the next phase of the algorithm creation.
>
> I was hoping to get a bit more detail on regression. Will you be applying a linear or logistic regression model? It wasn’t clear in the meeting, and I want to align on expectations.
>
> Thank you,  
> **Ursula Sayo**  
> Operations Manager  
> Waze

### Email from May Santner, Data Analysis Manager

> **Subject:** RE: Details on Regression Model  
> **From:** "May Santner," `May@waze`  
> **Cc:** "Harriet Hadzic," `Harriet@waze`; "Chidi Ga," `Chidi@waze`; "Sylvester Esperanza," `Sylvester@Waze`; "Ursula Sayo," `Ursula@waze`
>
> Thank you for your email.
>
> Apologies that the details were not made clear in our meeting.
>
> To answer your question, we will build a binomial logistic regression model. Because we want to predict user churn, the binomial logistic regression model will be our confirmation for how best to proceed with the ML algorithm in the final phase of the project.
>
> Our team will be working on getting you the results of our analysis this week.
>
> Feel free to reach out with additional questions.
>
> Many thanks,  
> **May Santner**  
> Data Analysis Manager  
> Waze

### Email from May Santner, Data Analysis Manager

> **Subject:** RE: Details on Regression Model  
> **From:** "May Santner," `May@waze`  
> **Cc:** "Chidi Ga," `Chidi@waze`
>
> Hello team!
>
> Would you two mind completing the following?
>
> - Build a binomial logistic regression model in a code notebook
> - Write an executive summary of your results
>
> I’d appreciate a chance to review your work before you send it over to Ursula, but write the summary as if you’re addressing the leadership team.
>
> Best regards,  
> **May Santner**  
> Data Analysis Manager  
> Waze

---

## Step-By-Step Instructions

Follow the instructions to complete the activity. Then, go to the next course item to compare your work to a completed exemplar.

### Step 1: Access the Templates

To use the templates for this course item, click each link below and select **Use Template**.

**Link to templates:**
- Course 4 PACE strategy document
- Course 4 executive summary

**OR**

If you do not have a Google account, you can download the templates directly from the attachments below.

> **Note:** The following lab is also the next course item. Once you complete and submit your end-of-course project activity, return to the lab instructions’ page and click **Next** to continue on to the exemplar reading.

To access the end-of-course project lab, click the following link and select **Open Lab**:
- Course 4 Waze project lab

Your Python notebook for this project includes a guided framework that will assist you with the required coding. Input the code and answer the questions in your Python notebook to build a regression model. You’ll find helpful reminders for tasks like:
- Model building and evaluation
- Checking model assumptions
- Interpreting model results

You will also discover questions in this Python notebook designed to help you gather the relevant information you’ll need to write an executive summary for your team.

Use your completed PACE strategy document and Python notebook to help you prepare your executive summary in the next step.

---

### Dataset Overview

This project uses a dataset called `waze_dataset.csv`. It contains synthetic data created for this project in partnership with Waze. Examine each data variable gathered.

The dataset contains:
- **14,999 rows** – each row represents one unique user
- **12 columns**

| Column name | Type | Description |
| :--- | :--- | :--- |
| `label` | `obj` | Binary target variable (“retained” vs “churned”) for if a user has churned anytime during the course of the month |
| `sessions` | `int` | The number of occurrence of a user opening the app during the month |
| `drives` | `int` | An occurrence of driving at least 1 km during the month |
| `device` | `obj` | The type of device a user starts a session with |
| `total_sessions` | `float` | A model estimate of the total number of sessions since a user has onboarded |
| `n_days_after_onboarding` | `int` | The number of days since a user signed up for the app |
| `total_navigations_fav1` | `int` | Total navigations since onboarding to the user’s favorite place 1 |
| `total_navigations_fav2` | `int` | Total navigations since onboarding to the user’s favorite place 2 |
| `driven_km_drives` | `float` | Total kilometers driven during the month |
| `duration_minutes_drives` | `float` | Total duration driven in minutes during the month |
| `activity_days` | `int` | Number of days the user opens the app during the month |
| `driving_days` | `int` | Number of days the user drives (at least 1 km) during the month |

---

### PACE Strategy Document

The Course 4 PACE strategy document includes questions that will help guide you through the Course 4 Waze project. Answer the questions in your PACE strategy document to prepare for using Python to organize your data and build a regression model.

As a reminder, the PACE strategy document is designed to help you complete the contents for each of the templates provided. You may navigate back and forth between the PACE strategy document and the Python notebook. Make sure your PACE strategy document is complete before preparing your executive summary.

### Executive Summary Guidelines

Your executive summary will keep your Waze teammates and stakeholders informed of your progress. The one-page format is designed to respect teammates and stakeholders who may not have time to read and understand an entire report.

First, select one of the executive summary design layouts from the provided template. Then, add the relevant information. Your executive summary should include the following:
- A summary of the variables analyzed in your regression model
- The results of your analysis
- Recommendations or insights based on your results

Complete your executive summary to effectively communicate your results to the Waze leadership team.

> **Pro Tip: Save the templates**  
> Finally, be sure to save a blank copy of the templates you used to complete this activity. You can use them for further practice or in your professional projects. These templates will help you work through your thought processes and demonstrate your experience to potential employers.

---

## What to Include in Your Response

Later, you will have the opportunity to self-assess your performance using the criteria listed below. Be sure to address the following elements in your completed activity:

**Course 4 PACE strategy document:**
- Answer the questions in the PACE strategy document

**Course 4 Python notebook:**
- Build a regression model

**Course 4 executive summary:**
- Identify the outcome and impact of your work for this data project