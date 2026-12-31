# Discs 2 and 3 with Aerith alive: changed lines, a few new ones, and the team menus that forgot her.
from edit import *
ifparty=lambda c:'cb03'+f'{len(bytes.fromhex(c))+1:02x}'+c      # only when Aerith is in the party
def story():
    P=[]
    s=Scene('LOSIN2').say(
        _105='{Cloud}/"My hands weren\'t mine back there./I came so close to hurting {Aerith}."//"He can still pull my strings./Some of this isn\'t me."',
        _107='{Cloud}/"I\'m still going after him."//"He took my town, and now/he came for {Aerith}."//"He won\'t get a third chance."',
        _119='{Cloud}/"{Aerith}, did your prayer/get through?"//{Aerith}/"Something answered me./Then it was held down."//"If he calls Meteor first,/the answer may be too late."'); P+=s.done()
    s=Scene('SNMAYOR').say(
        _70='"Recordings of a living Ancient?/Splendid! I want them!"//{Aerith}/"...Mom. Dad.//So that\'s how you sounded."'); P+=s.done()
    s=Scene('BUGIN1A').say(
        _29='{Cloud}/"I keep seeing {Aerith}/up on that altar."//"She was asking for help./Not for her. For everyone."//"I was so relieved to have her back,/I never asked what she prayed for."//"So why is it still so quiet?"',
        _34='{Tifa}/"Meteor keeps coming./Nothing has changed."',
        _35='{Aerith}/"Someone heard me. I\'m sure./Then a door closed..."',
        _37='{Cid}/"You wanna haul us/all the way back there?"',
        _41='{Cloud}/"We ran before we looked around."//"That city knows something./I want to see the altar again."',
        _42='{Red}/"Then our road/leads back to the city."'); P+=s.done()
    s=Scene('WHITE1').say(
        _47='{Cloud}/"We\'d need the White Materia."',
        _48='{Cloud}/"{Aerith}, it was yours."',
        _49='{Cloud}/"You were holding it when/Sephiroth dropped from above./It rolled into the water..."',
        _50='{Cloud}/"So how do we find it now?"',
        _148='{Cloud}/"{Aerith}.../You should have told me/what you were carrying."'); P+=s.done()
    s=Scene('WHITE2').say(
        _92='{Cloud}/"{Aerith}. So you already/called for Holy."//"The day I handed him/the Black Materia.../you spoke to me in a dream."//"You told me it had to be you,/and that the way to do it/was hidden in this place."//"It was Holy all along./You came here alone/so nobody else had to."//"You gave everyone a chance./It almost took you from us."',
        _93='{Cloud}/"Forgive me, {Aerith}./I was slow to see it."//"You slipped away in the night,/and I only just caught up."//"You don\'t have to hold it/by yourself any more."//"From here on,/leave the fighting to me."',
        _101='{Tifa}/"{Aerith} opened the door./We just have to walk through it."',
        _102='{Barret}/"Girl did the hard part./Now it\'s our turn!"',
        _103='{Red}/"I will not see/her courage wasted."',
        _104='{Cid}/"Flower girl got us a shot./Damned if I\'m gonna miss!"',
        _105='{Cait}/"She dealt us a winnin\' hand./Let\'s play it right!"',
        _106='{Vincent}/"A light this small.../is still worth guarding."',
        _107='{Yuffie}/"Best treasure ever!/No way I\'m dropping it!"',
        _109='{Cloud}/"The stone is shining./Your prayer made it, {Aerith}."//"Then where is Holy?/What is keeping it down?"')
    s.script(7,3,s.talk('{Aerith}/"Not you, {Cloud}. WE."'))
    s.script(7,4,s.talk('{Aerith}/"I only asked the question./All of us are the answer."',90,10)); P+=s.done()
    s=Scene('FSHIP_2').say(
        _27='{Red}/"The Planet listened to {Aerith}./A path lies open."',
        _28='{Cid}/"Then quit yappin\'/and let\'s fly in there!"',
        _29='{Cloud}/"{Aerith}..."//{Aerith}/"Don\'t say it like that./I\'m standing right here."//{Cloud}/"Good./Stay that way."',
        _30='{Cloud}/"We go in as one."//"Her prayer is down there,/and Sephiroth is holding it shut."',
        _31='{Cloud}/"So we open it."'); P+=s.done()
    s=Scene('FSHIP_25').say(
        _128='{Tifa}/"Do you ever think about/{Aerith} on that altar?/What was in her head?"',
        _129='{Cloud}/"I figured she had/said her goodbyes."',
        _130='{Tifa}/"No. Not {Aerith}."//"She had plans for after./And now she gets them."',
        _131='"Have you noticed? It\'s always/\'when this is over\' with her."//"She has a whole list."',
        _132='{Tifa}/"Things were hard for her/as a kid. She skips that part."//"Maybe that\'s why she\'s in/such a hurry for tomorrow."//"Let\'s make sure/she gets to see it."',
        _151='{Barret}/"And {Aerith}...she\'s alive."//"That sword was THIS close./I still see it when I sleep."//"Ain\'t nobody takin\' her again./Not Shinra. Not Sephiroth."',
        _161='{Red}/"{Aerith} scratches my ears when/she thinks no one is looking."//"It is not dignified./Please do not tell her to stop."//"I told her I was sorry/about the day we met./She laughed."',
        _181='{Cait}/"I got word to Elmyra./Her girl\'s safe with us."//"There were tears, happy ones!/Wee Marlene was dancin\'/round the kitchen!"',
        _193='{Cid}/"{Aerith}? Hah!"//"I let her take the wheel once./Nearly hit a mountain,/and she laughed the whole way!"'); P+=s.done()
    # the church: no ghost
    P+=Scene('CHRIN_1A').put(0x5d2,'101b').put(0x5fb,'00').done()
    # crater forks: Aerith goes where Cloud goes, unless the player swaps her out
    s=Scene('LAS0_8').put(0x928,'ca0003fe').put(0x9aa,'02')
    s.insert(0xa19,3,'40003d'+ifparty(s.talk('{Aerith}/"I\'m staying with you, {Cloud}./Somebody has to."',96,96))); P+=s.done()
    P+=Scene('LAS2_1').put(0x8c7,'ca0003fe').put(0x943,'02').done()
    # sets up the ending film, where Cloud says "I think I can meet her... there" and Tifa says "Let's go meet her"
    P+=Scene('LAS4_0').say(_75='{Cloud}/"I can\'t tell you that./It\'s the Planet\'s choice now."//{Aerith}/"It heard us. I can feel it."',
        _76='{Aerith}/"It needs me./Meet me there!"').done()
    # last battle: up to three teams. The game removes everyone already picked, one by one, but never Aerith
    s=Scene('LASTMAP'); C=[1,2,3,4,8,6,5,7]
    def pick(lo,hi,slots,cloud=False):
        b=('cd0000' if cloud else '')+''.join(f'14f0{v:02x}{c:02x}0004cd00{c:02x}' for v in slots for c in C)+'cafefefe'
        n=len(bytes.fromhex(b)); assert n<=hi-lo,(n,hi-lo); s.put(lo,b+'00'*(hi-lo-n))
    pick(0x1f81,0x2021,(0x61,0x62),True); pick(0x2053,0x213b,(0x63,0x64,0x65)); pick(0x215b,0x2243,(0x66,0x67,0x68))
    b='14500301'+'00'+'xx'+''.join('cd01%02x'%c for c in (0,1,2,3,4,8,6))+'1430cf010604cd0105'+'14d050040604cd0107'
    n=len(b)//2; back=0x1c35+n-0x1bc8; b=b.replace('xx',f'{n+2-5:02x}')+f'12{back:02x}'; s.put(0x1c35,b+'5f'*(0x1c67-0x1c35-len(b)//2))
    s.say(_28='{Tifa}/"Holy... {Aerith}..."//{Aerith}/"It\'s listening!/Keep calling!"',
        _33='{Cloud}/"{Aerith}\'s prayer, and ours."//"We carried them all this way./Planet, what\'s your answer?"')
    P+=s.done(); return P
if __name__=='__main__':
    P=story(); print(len(P),'patches',sum(len(p[2]) for p in P),'bytes')
    from collections import Counter
    for n in dict.fromkeys(p[0] for p in P): print(n,sum(p[0]==n for p in P),sum(len(p[2]) for p in P if p[0]==n))
