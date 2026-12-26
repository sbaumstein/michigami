import os
import sys

import tweepy


def get_client():
    """Build the client from environment variables (GitHub Actions secrets)."""
    return tweepy.Client(
        consumer_key=os.environ["API_KEY"],
        consumer_secret=os.environ["API_SECRET"],
        access_token=os.environ["ACCESS_TOKEN"],
        access_token_secret=os.environ["ACCESS_TOKEN_SECRET"],
    )


# Losing by at least this many points counts as a blowout.
BLOWOUT_MARGIN = {"football": 17, "basketball": 20}


def michigami_text(mich_score, opp_score, opp_name, num_michigami, sport):
    score_line = f"UMICH {mich_score} - {opp_score} {opp_name}"

    if mich_score > opp_score:
        return f"{score_line} \nFinal! Michigan gets the win! \n \nThat's Michigami! There have been {num_michigami} unique scores in Michigan {sport} history! \nGO BLUE!"

    if opp_score - mich_score >= BLOWOUT_MARGIN[sport]:
        return f"{score_line} \nFinal. Absolutely embarrassing. \n \nWe got blown out AND it's a Michigami. Michigan {sport} has {num_michigami} unique scores in its history, and I wish this wasn't one of them. \ngo blue, i guess."

    return f"{score_line} \nFinal. Ugh. This one hurts. \n \nOf course it's a Michigami. We found a brand new way to lose. There have been {num_michigami} unique scores in Michigan {sport} history, and I already hate this one. \ngo blue."


def michigami_tweet(mich_score, opp_score, opp_name, num_michigami, sport):
    client = get_client()
    tweet_text = michigami_text(mich_score, opp_score, opp_name, num_michigami, sport)
    response = client.create_tweet(text=tweet_text)
    print("Tweet posted successfully:", response)

def not_michigami_tweet(mich_score, opp_score, opp_name, num_times, most_recent, earliest, sport):
    client = get_client()

    if mich_score > opp_score:
        if num_times == 1:
            tweet_text = f"UMICH {mich_score} - {opp_score} {opp_name} \nFinal! Michigan gets the win! \n \nNo Michigami. That {sport} score has happened {num_times} time before, most recently on {most_recent}. GO BLUE!"
        else:
            tweet_text = f"UMICH {mich_score} - {opp_score} {opp_name} \nFinal! Michigan gets the win! \n \nNo Michigami. That {sport} score has happened {num_times} times before, most recently on {most_recent}, and for the first time ever on {earliest}. GO BLUE!"
    
    else:
        if num_times == 1:
            tweet_text = f"UMICH {mich_score} - {opp_score} {opp_name} \nFinal. \n \nNo Michigami. That {sport} score has happened {num_times} time before, most recently on {most_recent}. go blue."
        else:
            tweet_text = f"UMICH {mich_score} - {opp_score} {opp_name} \nFinal. \n \nNo Michigami. That {sport} score has happened {num_times} times before, most recently on {most_recent}, and for the first time ever on {earliest}. go blue."

    response = client.create_tweet(text=tweet_text)
    print("Tweet posted successfully:", response)

if __name__ == "__main__":
    mich_score = int(sys.argv[1])
    opp_score = int(sys.argv[2])
    opp_name = sys.argv[3]
    num_michigami = sys.argv[4]
    sport = sys.argv[5]

    michigami_tweet(mich_score, opp_score, opp_name, num_michigami, sport)
