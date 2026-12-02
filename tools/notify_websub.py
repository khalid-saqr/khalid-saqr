"""Announce the public Atom feed to its advertised WebSub hub."""
import urllib.parse
import urllib.request

FEED="https://khalid-saqr.github.io/khalid-saqr/feed.xml"
HUB="https://pubsubhubbub.appspot.com/"

def main():
    body=urllib.parse.urlencode({"hub.mode":"publish","hub.url":FEED}).encode()
    request=urllib.request.Request(HUB,data=body,headers={"Content-Type":"application/x-www-form-urlencoded","User-Agent":"KhalidSaqrResearch/1.0"},method="POST")
    with urllib.request.urlopen(request,timeout=30) as response:
        print(f"WebSub hub HTTP {response.status}: feed update submitted.")

if __name__=="__main__": main()
