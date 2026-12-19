# Our win forecast

The dashboard shows two pregame win chances for UCLA. One is ESPN's matchup predictor (FPI for football, BPI for basketball). The other comes from a small Elo model in `forecast.py`, fit on `data/ucla_games.csv` alone. This page derives that model step by step and reports how both forecasts have done.

## The constraint that shapes the model

The CSV holds only UCLA's games. Ordinary Elo rates every team from its own results, but here an opponent appears only when it plays UCLA, usually once or twice a season. That is far too little to rate it from scratch. What the CSV does have for every opponent is its overall record that season (`opp_record`). So UCLA gets a proper Elo rating, updated game by game, and each opponent's rating is read off its record.

## Step 1: the opponent's record before the game

Write the opponent's record as $w$ wins, $l$ losses and $t$ ties, counting only its games played before the one being predicted, with $n' = w + l + t$. The scraper rebuilds this from the opponent's own ESPN schedule (`opp_record_pre` in the CSV). Using the record as it stood at tip-off matters: the opponent's final record would carry its later results into the forecast, and for a game already played it would even include the result being predicted (a team UCLA beat would look one loss weaker, which pushes UCLA's predicted chance up in exactly the games UCLA won). An earlier version used the final record with the UCLA games subtracted, and its track record was noticeably better than this honest one (see "How it has done").

Every opponent starts its season at 0-0, so early-season forecasts lean almost entirely on the prior in Step 2, which is why that prior starts from last season's record. To keep the notation of the later steps, write $w' = w$, $l' = l$ and $t' = t$.

## Step 2: shrink the win share toward last season

A 3-0 record in November does not mean a team wins every game, and a 0-0 record in September says nothing at all. So the record is padded with $m$ pseudo games played at the opponent's win share from last season, $q$, which pulls small samples toward how the team did a year ago while leaving long records nearly untouched:

$$
\tilde p = \frac{w' + \tfrac12 t' + m\,q}{n' + m}, \qquad m = 8.
$$

Last season's share is itself lightly shrunk, by one phantom win and one phantom loss (Laplace's rule of succession), so a final record of $W$ wins, $L$ losses and $T$ ties gives

$$
q = \frac{W + \tfrac12 T + 1}{W + L + T + 2},
$$

and an opponent with no record from last season gets $q = \tfrac12$. Both shrinkages keep $\tilde p$ strictly between 0 and 1, which Step 3 needs. In week 1, with $n' = 0$, the formula gives $\tilde p = q$ exactly, and by week 8 the current season and last season carry equal weight.

## Step 3: turn the win share into a rating

Elo models the chance that a team rated $d$ points above its opponent wins as

$$
P(\text{win}) = \frac{1}{1 + 10^{-d/400}}.
$$

Ask what rating gap against an average team would produce a win share of $\tilde p$, and solve for $d$:

$$
\tilde p = \frac{1}{1 + 10^{-d/400}}
\;\Longrightarrow\; \frac{1}{\tilde p} - 1 = 10^{-d/400}
\;\Longrightarrow\; \frac{1 - \tilde p}{\tilde p} = 10^{-d/400}
\;\Longrightarrow\; \log_{10}\frac{1 - \tilde p}{\tilde p} = -\frac{d}{400}
\;\Longrightarrow\; d = 400 \log_{10}\frac{\tilde p}{1 - \tilde p}.
$$

So $d$ is 400 times the base-10 log odds of the win share. An average team is rated $1500$, which gives

$$
R_{\text{opp}} = 1500 + 400\, c \log_{10}\frac{\tilde p}{1 - \tilde p}.
$$

The scale $c$ is fit from the data rather than fixed at 1. A record is earned against that team's own schedule, not against an average team, and the shrinkage in Step 2 compresses every record toward .500. The fitted $c$ absorbs both effects.

## Step 4: UCLA's chance in one game

UCLA carries one rating per sport, $R_{\text{UCLA}}$. Let $s = +1$ at home, $s = -1$ away and $s = 0$ at a neutral site, and let $H$ be the home edge in rating points. The pregame forecast is

$$
\hat p = \frac{1}{1 + 10^{-(R_{\text{UCLA}} - R_{\text{opp}} + sH)/400}}.
$$

## Step 5: update after the game

Score the result as $S = 1$ for a UCLA win, $0$ for a loss and $\tfrac12$ for a tie, and let $\Delta$ be the final margin in points. UCLA's rating moves in proportion to the surprise, weighted by how decisive the game was:

$$
R_{\text{UCLA}} \leftarrow R_{\text{UCLA}} + K\, g(\Delta)\,(S - \hat p), \qquad g(\Delta) = \frac{\ln(|\Delta| + 1)}{\ln 11}.
$$

A win UCLA was given a 90% chance of earns only $0.1K\,g(\Delta)$ points, while an upset loss at the same odds costs $0.9K\,g(\Delta)$. The weight is scaled so a 10-point game counts fully, $g(10) = 1$. A 1-point game counts for $g(1) = \ln 2/\ln 11 \approx 0.29$ and a 40-point rout for $g(40) = \ln 41/\ln 11 \approx 1.55$. The logarithm lets a blowout say more than a close game without letting a 50-point rout against a weak team swamp the rating. Without the weight (every game counting as $g = 1$) the in-sample log loss is $0.424$ instead of $0.418$. FiveThirtyEight's version, which also shrinks the weight when the favorite wins big, did slightly worse here ($0.420$). The forecast for each game uses only the rating built from earlier games and the opponent's record before that game, so every number in the track record below was available before tip-off.

## Step 6: between seasons

Rosters turn over, so ratings are commonly pulled back toward the mean between seasons:

$$
R_{\text{UCLA}} \leftarrow 1500 + \lambda\,(R_{\text{UCLA}} - 1500), \qquad 0.5 \le \lambda \le 1.
$$

Each sport starts at $1500$ in the first season in the CSV. That season is treated as a warm-up and left out of both the fitting and the track record, since a rating that starts at average needs some games to find UCLA's level.

## Step 7: fitting the four parameters

The parameters are $\theta = (K, H, c, \lambda)$. For each candidate $\theta$ the model walks every game in date order and records $\hat p_i(\theta)$. With $y_i = 1$ for a UCLA win and $0$ for a loss, the fit minimizes the mean log loss over the $N$ scored games (played, past the warm-up season, ties dropped):

$$
\mathcal{L}(\theta) = -\frac{1}{N} \sum_{i=1}^{N} \Big[\, y_i \log \hat p_i(\theta) + (1 - y_i) \log\big(1 - \hat p_i(\theta)\big) \Big].
$$

This is the negative log likelihood of the results under the model, so the minimizer is the maximum likelihood estimate on the grid. The search is exhaustive over

$$
K \in \{8, 16, \dots, 240\}, \quad H \in \{0, 10, \dots, 200\}, \quad c \in \{0.2, 0.3, \dots, 3.0\}, \quad \lambda \in \{0.5, 0.6, \dots, 1.0\},
$$

about 110,000 combinations, run as one vectorized pass over the games with NumPy. A gradient method would be faster, but Elo's sequential updates make the gradient awkward and the grid takes about a second. The app caches the result and refits only when the data changes.

On the December 19, 2026 snapshot the fit is $K = 72$, $H = 90$, $c = 1.0$ and $\lambda = 1.0$ over $N = 205$ games, with log loss $0.418$. The home edge of 90 points is worth about 13 percentage points in an even game, since $1/(1 + 10^{-90/400}) \approx 0.63$. $\lambda$ sits at the top of its range, meaning the data prefer no pull toward 1500 at all. That makes sense for programs that are consistently above average, where regressing to 1500 throws away real information. Regressing toward each program's own long-run level would be the better design once there are more seasons to estimate it from. The prior weight $m$ was chosen outside the grid by comparing $m \in \{2, 4, 6, 8, 12, 16, 24\}$: the log loss was lowest at $m = 8$, though everything from 4 to 16 was within $0.002$ (tested before the margin weight of Step 5 was added).

## Step 8: scoring the forecasts

Two scores are shown, both computed on the same games (scored games where ESPN also has a number). **Called** counts games where the forecast gave the eventual winner better than even odds, $\mathbf 1\{(\hat p_i > 0.5) = y_i\}$. The **Brier score** is the mean squared error of the probability,

$$
\text{BS} = \frac{1}{N} \sum_{i=1}^{N} (\hat p_i - y_i)^2,
$$

which rewards being confident and right while punishing confidence that turns out wrong. Always saying 50% scores $0.25$, and lower is better.

## How it has done

All scored games where ESPN also has a number, December 19, 2026 snapshot. That is 204 of the 205 games used in the fit (ESPN has nothing for one 2025-26 women's basketball game). The parameters were fit on these same games, so this flatters our model somewhat:

| | Games | Called (ESPN) | Called (ours) | Brier (ESPN) | Brier (ours) |
|---|---:|---:|---:|---:|---:|
| Football | 37 | 25 | 19 | 0.202 | 0.257 |
| Men's basketball | 81 | 64 | 62 | 0.147 | 0.171 |
| Women's basketball | 86 | 82 | 80 | 0.045 | 0.056 |
| All | 204 | 171 | 161 | 0.114 | 0.138 |

A fairer test tunes the parameters on 2024-25 alone ($K = 72$, $H = 70$, $c = 0.9$, $\lambda = 1.0$) and scores the 120 games of 2025-26 and 2026-27 that the tuning never saw. There ESPN called 100 to our 96, with a Brier score of $0.111$ against our $0.125$. By sport over those games: football $0.216$ against our $0.239$ (25 games), men's basketball $0.127$ against $0.153$ (47) and women's basketball $0.040$ against our $0.038$ (48).

To judge whether the gap is real, take the per-game difference $d_i = (\hat p^{\,\text{ours}}_i - y_i)^2 - (\hat p^{\,\text{ESPN}}_i - y_i)^2$. Its mean is the difference in Brier scores, with standard error $s_d/\sqrt{N}$. In sample $\bar d = +0.024$ with standard error $0.009$ ($N = 204$), about 2.6 standard errors, so ESPN is genuinely better. Out of sample $\bar d = +0.013$ with standard error $0.012$ ($N = 120$), the same direction but too few games to be sure.

That is the expected outcome. ESPN rates every team from every game it plays, with rosters and efficiency stats. Our model sees one team's schedule and a column of records. The earlier version, which used opponents' final records, looked level with ESPN (in sample $0.125$ against $0.114$, out of sample $0.107$ against $0.111$), and the whole difference came from knowing how the opponent's season turned out.

## Caveats

- **Early-season records say little.** An opponent's record entering week 1 is 0-0, so early forecasts rest on its record from last season. That helps only a little: against a prior at .500 with $m = 2$, it lowers the in-sample log loss from $0.429$ to $0.424$ and the out-of-sample Brier score from $0.126$ to $0.125$. Rosters turn over, so last season is only a rough guide.
- **Records ignore schedule strength.** A 13-0 team that played weak opponents looks the same as a 13-0 team that played strong ones. In December 2026 the model gave UCLA women's basketball 68% against an unbeaten South Carolina (36-4 last season) while ESPN said 6%.
- **ESPN's number for past games is whatever ESPN still serves.** The predictor endpoint returns a value for finished games, but its `lastModified` can fall after the game (for one September 2023 game it reads January 2024). It is presumably the pregame number, but that is not verified.
- **One $K$ for all sports.** A separate step size per sport was tested by scaling $K$ for one sport at a time by $0.5$, $1.5$, $2$ and $3$ (refitting the rest each time). No variant moved the Brier score by more than $0.002$ in or out of sample, which is noise on about 200 games, and football, with the shortest season, slightly preferred a smaller step rather than a larger one. So one $K$ stays. Margin of victory is now in the update (Step 5).
