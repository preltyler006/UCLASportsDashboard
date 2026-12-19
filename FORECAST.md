# Our win forecast

The dashboard shows two pregame win chances for UCLA. One is ESPN's matchup predictor (FPI for football, BPI for basketball). The other comes from an Elo model in `forecast.py` that rates every Division I team from every game it plays. This page derives that model step by step and reports how both forecasts have done.

## Data

`scrapers/scrape_league.py` pulls every completed game from ESPN's public scoreboard, one request per date, for FBS and FCS football and for men's and women's Division I basketball, from the 2022-23 season on. On the December 19, 2026 snapshot that is 61,954 games in `data/league_games.csv`, each with its date, the home and away team, whether the site was neutral and the final score. `data/d1_teams.csv` lists the 1,491 current Division I teams across the three sports. UCLA's own schedule, ESPN's pregame number and the results shown on the page still come from `data/ucla_games.csv`.

An earlier version saw only UCLA's games and rated opponents from their win-loss records. Rating every team from its own games is the main improvement, because a record cannot tell a 10-2 team that played a weak schedule from one that played a strong one. "Earlier versions" below compares the two.

## Step 1: starting ratings

Each team has one rating per sport. A team starts at $1500$ the first time it appears if it is in Division I, and at $1500 - G$ otherwise:

$$
R_0 = \begin{cases} 1500 & \text{Division I} \\ 1500 - G & \text{otherwise.} \end{cases}
$$

Non-Division I schools show up only when they visit a Division I team, usually once or twice a season, and they almost always lose. Starting them at average would let every Division I team that beats one gain rating points it did not earn. The gap $G$ is fit from the data (Step 5).

## Step 2: the chance of winning one game

Elo models the chance that a team rated $d$ points above its opponent wins as

$$
P(\text{win}) = \frac{1}{1 + 10^{-d/400}},
$$

so a 400-point edge means 10-to-1 odds. For a game between a home team rated $R_h$ and an away team rated $R_a$, let $s = 1$ at the home team's site and $s = 0$ at a neutral one, and let $H$ be the home edge in rating points. The home team's pregame chance is

$$
\hat p = \frac{1}{1 + 10^{-(R_h - R_a + sH)/400}}.
$$

For a UCLA game the page shows $\hat p$ when UCLA is at home and $1 - \hat p$ when it is away. Upcoming games are not in the league file yet, so they use each team's latest rating in the same formula.

## Step 3: the update after a game

Score the result as $S = 1$ for a home win, $0$ for a loss and $\tfrac12$ for a tie, and let $\Delta$ be the home team's margin in points. Both ratings move by the same amount in opposite directions, in proportion to the surprise and weighted by how decisive the game was:

$$
R_h \leftarrow R_h + K\, g(\Delta)\,(S - \hat p), \qquad R_a \leftarrow R_a - K\, g(\Delta)\,(S - \hat p), \qquad g(\Delta) = \frac{\ln(|\Delta| + 1)}{\ln 11}.
$$

Because the two changes cancel, the total of all ratings stays fixed, which keeps $1500$ meaning an average Division I team. A win the home team was given a 90% chance of earns only $0.1K\,g(\Delta)$ points, while an upset loss at the same odds costs $0.9K\,g(\Delta)$. The weight is scaled so a 10-point game counts fully, $g(10) = 1$. A 1-point game counts for $g(1) = \ln 2/\ln 11 \approx 0.29$ and a 40-point rout for $g(40) = \ln 41/\ln 11 \approx 1.55$. The logarithm lets a blowout say more than a close game without letting a rout of a weak team swamp the rating.

Each forecast uses only ratings built from games before it, so every number in the track record below was available before tip-off.

## Step 4: between seasons

Rosters turn over, so at a team's first game of a new season its rating is pulled part of the way back to where it started:

$$
R \leftarrow R_0 + \lambda\,(R - R_0), \qquad 0.6 \le \lambda \le 1,
$$

with $R_0$ from Step 1. The 2022-23 season is a warm-up. Every team starts it from scratch, so it is left out of both the fitting and the track record. That leaves UCLA's games from 2023-24 on to score.

## Step 5: fitting the parameters

Each sport gets its own $\theta = (K, H, \lambda, G)$, since a home edge in basketball means something different from one in football and there are thousands of games per sport to estimate them from. For each candidate $\theta$ the model walks every game of that sport in date order and records $\hat p_i(\theta)$ for the home team. With $y_i = 1$ for a home win and $0$ for a loss, the fit minimizes the mean log loss over the $N$ games after the warm-up season (ties dropped):

$$
\mathcal{L}(\theta) = -\frac{1}{N} \sum_{i=1}^{N} \Big[\, y_i \log \hat p_i(\theta) + (1 - y_i) \log\big(1 - \hat p_i(\theta)\big) \Big].
$$

This is the negative log likelihood of the results under the model, so the minimizer is the maximum likelihood estimate on the grid. The search is exhaustive over

$$
K \in \{40, 60, \dots, 240\}, \quad H \in \{20, 40, \dots, 160\}, \quad \lambda \in \{0.6, 0.7, \dots, 1.0\}, \quad G \in \{0, 300, \dots, 1200\},
$$

2,200 combinations per sport, run as one vectorized pass over the games with NumPy. The whole fit takes about five seconds, and the app caches it until the data changes. On the December 19, 2026 snapshot:

| | Games | $K$ | $H$ | $\lambda$ | $G$ | Log loss |
|---|---:|---:|---:|---:|---:|---:|
| Football | 6,678 | 80 | 80 | 0.7 | 300 | 0.556 |
| Men's basketball | 21,305 | 60 | 80 | 0.7 | 900 | 0.500 |
| Women's basketball | 20,273 | 80 | 60 | 0.8 | 900 | 0.453 |

A home edge of 80 points is worth about 11 percentage points in an even game, since $1/(1 + 10^{-80/400}) \approx 0.61$. In basketball $G = 900$ makes a non-Division I visitor close to a certain loss, which matches how those games go.

UCLA's 284 scored games are under 1% of the 48,256 games the parameters were fit on, so the comparison with ESPN below is close to out of sample.

## Step 6: scoring the forecasts

Two scores are shown, both computed on the same games (scored UCLA games where ESPN also has a number). **Called** counts games where the forecast gave the eventual winner better than even odds, $\mathbf 1\{(\hat p_i > 0.5) = y_i\}$, so an exact 50% is never a correct call. The **Brier score** is the mean squared error of the probability,

$$
\text{BS} = \frac{1}{N} \sum_{i=1}^{N} (\hat p_i - y_i)^2,
$$

which rewards being confident and right while punishing confidence that turns out wrong. Always saying 50% scores $0.25$, and lower is better.

## How it has done

UCLA's scored games from 2023-24 through December 19, 2026, where ESPN also has a number:

| | Games | Called (ESPN) | Called (ours) | Brier (ESPN) | Brier (ours) |
|---|---:|---:|---:|---:|---:|
| Football | 50 | 34 | 31 | 0.206 | 0.245 |
| Men's basketball | 114 | 86 | 79 | 0.161 | 0.189 |
| Women's basketball | 120 | 110 | 107 | 0.066 | 0.077 |
| All | 284 | 230 | 217 | 0.129 | 0.152 |

To judge whether the gap is real, take the per-game difference $d_i = (\hat p^{\,\text{ours}}_i - y_i)^2 - (\hat p^{\,\text{ESPN}}_i - y_i)^2$. Its mean is the difference in Brier scores, with standard error $s_d/\sqrt{N}$. Here $\bar d = +0.023$ with standard error $0.006$ ($N = 284$), more than three standard errors, so ESPN is genuinely better. By season the gap is $0.197$ against $0.166$ in 2023-24, $0.151$ against $0.119$ in 2024-25, $0.112$ against $0.104$ in 2025-26 and $0.144$ against $0.127$ so far in 2026-27. ESPN's ratings also use rosters, recruiting and efficiency stats, and they start each season from preseason projections rather than last season's rating pulled toward average.

## Earlier versions

The first versions saw only UCLA's games, so opponents were rated from their win-loss records: shrunk toward .500 (or toward last season's record), turned into rating points through their log odds and scaled by a fitted constant. On the 204 games from 2024-25 on, the scores of each version against ESPN's $0.114$ were:

| Version | Brier | Called (of 204) |
|---|---:|---:|
| Opponents' final records, UCLA games removed | 0.125 | 166 |
| Opponents' records before each game | 0.141 | 159 |
| Plus last season's record as the prior | 0.140 | 161 |
| Plus the margin weight of Step 3 | 0.138 | 161 |
| League-wide Elo (this model) | 0.134 | 165 |

The first row looks best, but it is not a real forecast. A final record includes the opponent's later results, so those forecasts knew how each opponent's season turned out. Restricting to the record each opponent brought into the game removed that leak and cost $0.016$, and each change since has won some of it back, the league-wide ratings most of all.

## Caveats

- **Four and a half seasons of data is enough.** Every team starts the 2022-23 warm-up at the same rating, which might seem to leave 2023-24 short of history. Starting three seasons earlier, in 2019-20, was tested: the fitted parameters came out identical and the Brier score on UCLA's games moved from $0.1517$ to $0.1515$. With $\lambda = 0.7$ a rating keeps $0.7^2 \approx 0.5$ of its edge after two offseasons, so older seasons wash out quickly and the extra 35,000 games are not worth the file size.
- **Season carry pulls toward the starting rating.** A program that is strong year after year is pulled toward average every offseason. ESPN starts each season from preseason projections instead.
- **ESPN's number for past games is whatever ESPN still serves.** The predictor endpoint returns a value for finished games, but its `lastModified` can fall after the game (for one September 2023 game it reads January 2024). It is presumably the pregame number, but that is not verified.
- **Division I membership is current.** `d1_teams.csv` lists today's members, so a school that moved up to Division I during the data window starts below average in its earlier seasons.
