"""PER100 match reader. Python 3.10+, standard library only."""
import argparse
from datetime import datetime
from getpass import getpass
import json
import math
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

BET_URL = 'https://bets.per100.pro/api/bets/v1/games'
OPENAI_URL = 'https://api.openai.com/v1/responses'
OLLAMA_URL = 'http://127.0.0.1:11434/api/chat'


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_json(url, *, bearer=None, body=None, timeout=30):
    headers = {'Accept':'application/json'}
    if bearer:
        headers['Authorization']='Bearer '+bearer
    if body is not None:
        headers['Content-Type']='application/json'
    request = Request(url, headers=headers, data=json.dumps(body).encode() if body is not None else None)
    with build_opener(NoRedirect()).open(request, timeout=timeout) as response:
        return json.load(response)


def obj(value):
    return value if isinstance(value,dict) else {}


def numeric(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def same_score(first,second):
    return all(numeric(first.get(side)) and first[side]==second.get(side) for side in ('home','away'))


def time_difference(first,second):
    if not first or not second:
        return None
    try:
        return abs((datetime.fromisoformat(first.replace('Z','+00:00'))-datetime.fromisoformat(second.replace('Z','+00:00'))).total_seconds())
    except (ValueError,TypeError):
        return None


def table_row(market,model,book,allow,handicap=False):
    line=book.get('line')
    direction=gap=odds=None
    if allow and numeric(model) and numeric(line):
        # A quoted handicap is signed from the home side's perspective.
        change=round(model+line if handicap else model-line,2)
        if change:
            side=('home','away') if handicap else ('over','under')
            direction=side[change<0]
            odds=book.get(direction+'_odds')
            gap=change
        else:
            direction='equal'
            gap=0
    return {'market':market,'line':line,'model':-model if handicap and numeric(model) else model,
            'gap':gap,'direction':direction,'odds':odds}


def compare_match(payload, archive):
    if archive:
        snap=obj(payload.get('checkpoint'))
        model=obj(snap.get('model_checkpoint'))
        book=obj(snap.get('bookmaker'))
        quotes={q['market']:q for q in book.get('markets') or [] if q.get('horizon')=='MATCH'}
        aligned=snap.get('bookmaker_score_matches_model') is True
        score=model.get('score')
        shot_model=obj(model.get('shots'))
        shots_aligned=aligned
        quote_at=book.get('quote_at')
        status='Архив HT'
    else:
        live=obj(payload.get('live'))
        model=obj(live.get('projection'))
        book=obj(live.get('quotes'))
        official=obj(live.get('official'))
        score=official.get('score')
        status='Текущий LIVE' if live else 'Текущий LIVE недоступен'
        quote_at=book.get('fetched_at')
        grouped=obj(book.get('markets'))
        quotes={}
        for group, prefix in (('main','POINTS'),('2pt','2PM'),('3pt','3PM')):
            for field,suffix in (('total','TOTAL'),('it_h','HOME'),('it_a','AWAY')):
                row=obj(obj(grouped.get(group)).get(field))
                if row:
                    quotes[prefix+'_'+suffix]={**row,'over_odds':row.get('over'),'under_odds':row.get('under')}
        handicap=obj(obj(grouped.get('main')).get('hcp'))
        quotes['SPREAD_HOME']={**handicap,'home_odds':handicap.get('h_odds'),'away_odds':handicap.get('a_odds')}
        shots=obj(live.get('shot_projection_checkpoint'))
        shot_model=obj(shots.get('shots'))
        time_gap=time_difference(model.get('calculated_at'),quote_at)
        status_ok=str(model.get('comparison_status') or '').upper() in ('OK','ALIGNED','COMPARABLE','MATCHED','PASS','VALID')
        aligned=bool(book.get('open') and book.get('freshness')=='FRESH' and official.get('freshness')=='FRESH'
                     and same_score(obj(score),obj(book.get('score'))) and time_gap is not None and time_gap<=90 and status_ok)
        shot_gap=time_difference(shots.get('calculated_at'),quote_at)
        shots_aligned=aligned and shot_gap is not None and shot_gap<=90
    final=obj(model.get('final'))
    home,away=final.get('it1'),final.get('it2')
    readings={'POINTS_TOTAL':final.get('total'),'POINTS_HOME':home,'POINTS_AWAY':away,
              'SPREAD_HOME':home-away if numeric(home) and numeric(away) else None}
    for group, prefix in (('2pt','2PM'),('3pt','3PM')):
        for side in ('home','away','total'):
            readings[prefix+'_'+side.upper()]=obj(shot_model.get(group)).get(side)
    return {'status':status,'score':score,'bookmaker_score':book.get('score'),'model_at':model.get('calculated_at'),
            'quote_at':quote_at,'comparison_available':aligned,
            'markets':[table_row(key,value,obj(quotes.get(key)),shots_aligned if key.startswith(('2PM','3PM')) else aligned,
                                 key=='SPREAD_HOME') for key,value in readings.items()]}


def parse_args():
    parser=argparse.ArgumentParser(description='PER100 Bets API · LIVE, архив HT и роли игроков')
    parser.add_argument('--league',choices=['nba','euroleague','acb-liga','nbl','vtb'],default='nba')
    parser.add_argument('--season',default='2027')
    parser.add_argument('--game',required=True,help='game_id из ссылки, включая ведущие нули NBA')
    parser.add_argument('--period',choices=['MATCH','Q1','Q2','H1','Q3','Q4','H2'],default='MATCH')
    parser.add_argument('--lookback',choices=['5','10','20'],default='10')
    parser.add_argument('--home-player')
    parser.add_argument('--away-player')
    parser.add_argument('--player-roles',action='store_true')
    parser.add_argument('--lang',choices=['ru','en'],default='ru')
    phase=parser.add_mutually_exclusive_group()
    phase.add_argument('--checkpoint',choices=['HT'])
    phase.add_argument('--wait-ht',action='store_true',help='Ожидать сохранённую контрольную точку HT')
    model=parser.add_mutually_exclusive_group()
    model.add_argument('--openai',action='store_true',help='Один запрос к OpenAI после получения снимка')
    model.add_argument('--ollama-model',help='Имя скачанной локальной модели Ollama')
    model.add_argument('--json',action='store_true',help='Вывести ответ API JSON')
    parser.add_argument('--timeout-min',type=int,default=180)
    options=parser.parse_args()
    if not re.fullmatch(r'\d{4}',options.season) or not re.fullmatch(r'\d{1,12}',options.game) or options.timeout_min<1:
        parser.error('Проверьте season, game_id и время ожидания')
    if options.ollama_model and options.ollama_model.endswith(':cloud'):
        parser.error('Укажите скачанную локальную модель Ollama')
    return options


def fetch_match(args):
    key=os.environ.get('PER100_BETS_KEY') or getpass('PER100 Bets API key: ')
    params={'format':'agent','lang':args.lang,'period':args.period,'lookback':args.lookback}
    if args.player_roles:
        params['player_roles']='true'
    for side in ('home','away'):
        if player:=getattr(args,side+'_player'):
            params[side+'_player']=player
    if args.checkpoint or args.wait_ht:
        params['checkpoint']='HT'
    url=f'{BET_URL}/{args.league}/{args.season}/{args.game}/context?'+urlencode(params)
    expires=time.monotonic()+args.timeout_min*60
    if args.wait_ht:
        print('Ожидаю сохранённый HT. Проверяю Bets каждые 20 секунд.',file=sys.stderr)
    while True:
        try:
            payload=get_json(url,bearer=key)
        except HTTPError as error:
            if not args.wait_ht or error.code not in (429,502,503,504) or time.monotonic()>=expires:
                raise
            if error.code==429:
                time.sleep(min(60,max(0,expires-time.monotonic())))
        else:
            snap=obj(payload.get('checkpoint'))
            finished=obj(payload.get('game')).get('status')=='finished'
            pair=snap.get('available') and snap.get('bookmaker') and snap.get('model_checkpoint')
            if not args.wait_ht or pair and (snap.get('bookmaker_score_matches_model') or finished):
                return payload
            if finished:
                raise ValueError('Матч завершён. Полного сохранённого снимка HT нет.')
        if time.monotonic()>=expires:
            raise TimeoutError('Время ожидания HT истекло.')
        time.sleep(min(20,max(0,expires-time.monotonic())))


def analysis_text(args,payload,comparison):
    rules=Path(__file__).with_name('GPT_INSTRUCTIONS_RU.txt').read_text(encoding='utf-8-sig')
    system='Данные уже получены инструментом. Используй приложенный JSON. Ответь кратко.\n'+rules
    user=json.dumps({'evidence':payload,'checked_comparison':comparison},ensure_ascii=False,separators=(',',':'))
    if args.openai:
        key=os.environ.get('OPENAI_API_KEY') or getpass('OpenAI API key: ')
        response=get_json(OPENAI_URL,bearer=key,body={'model':os.environ.get('PER100_OPENAI_MODEL','gpt-6.1-terra'),
            'instructions':system,'input':user,'max_output_tokens':1500,'store':False},timeout=120)
        return '\n'.join(part['text'] for item in response.get('output',[]) for part in item.get('content',[]) if part.get('type')=='output_text')
    response=get_json(OLLAMA_URL,body={'model':args.ollama_model,'stream':False,'options':{'num_ctx':32768,'num_predict':1200},
        'messages':[{'role':'system','content':system},{'role':'user','content':user}]},timeout=240)
    return obj(response.get('message')).get('content') or ''


def main():
    # Keep Russian text and redirected JSON readable on Windows and other consoles.
    for stream in (sys.stdout,sys.stderr):
        if hasattr(stream,'reconfigure'):
            stream.reconfigure(encoding='utf-8',errors='replace')
    args=parse_args()
    stage='PER100 Bets'
    try:
        payload=fetch_match(args)
        if args.json:
            print(json.dumps(payload,ensure_ascii=False,indent=2)); return 0
        comparison=compare_match(payload,bool(args.checkpoint or args.wait_ht))
        if args.openai or args.ollama_model:
            stage='OpenAI' if args.openai else 'Ollama'
            text=analysis_text(args,payload,comparison)
            if text:
                print(text); return 0
            print('Модель не вернула текст. Ниже численная проверка.',file=sys.stderr)
        output = {**comparison, 'player_context':payload.get('player_context')} if args.player_roles else comparison
        print(json.dumps(output,ensure_ascii=False,indent=2))
    except HTTPError as error:
        print(f'{stage} · HTTP {error.code}',file=sys.stderr)
        return 2
    except (URLError,TimeoutError,ValueError) as error:
        print(f'{stage} · {error}',file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print('Ожидание остановлено.',file=sys.stderr)
        return 130
    return 0


if __name__=='__main__':
    raise SystemExit(main())
