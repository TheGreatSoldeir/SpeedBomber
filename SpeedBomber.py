##Import
from tkinter import *
from time import *
import math

##Globale Variablens und so
#Bewegungsgeschwindigkeitswerte und so
velocityIncrease = 1/15*28 #um diesen Wert erhöht sich die Velocity in eine Richtung pro Tick wenn man die Taste drückt
velocityTickMultiplier = 0.95 #damit wird die Velocity jeden Tick multipliziert
#Fenstergröße
fensterX = 1600
fensterY = 800
#Fenstergröße Y Dinge, damit oben nicht begehbarer Abstand ist, damit der Spieler nicht in der Siegesanzeige landet
fensterScoreSpace = 50
canvasY = fensterY - fensterScoreSpace

##Spieler
playerA_spawn = [fensterX/3*0.5, canvasY/2+fensterScoreSpace] #Spawnposition Spieler A
playerB_spawn = [fensterX/3*2.5, canvasY/2+fensterScoreSpace] #Spawnposition Spieler B
playerMaxHealth = 500 #max. Leben der Spieler
#siegessequenz
winPauseTime = 90 #wie lange bis zum Spielneustart in ticks

#bombe
bomb_fuseTime = 20 #Ticks, die die Bombe braucht, bis sie explodiert
bomb_explosionTime = 15 #wie lange die Explosion gezeichnet wird in ticks
bombCooldown = 10 #Ticks, die man warten muss, bis man eine weitere Bombe platzieren kann


###Funktionen
##World
# der World-Array beinhaltet Arrays mit allen Spielern und Bomben und sorgt dafür, dass die Siegessequenz funktioniert
def world_create(players):
    return [players, [], 0, False]
def world_createStandard():
    global playerImg, playerImg2
    return world_create([player_create(playerA_spawn[0], playerA_spawn[1], playerImg), player_create(playerB_spawn[0], playerB_spawn[1], playerImg2)])
#Siegessequenz Dinge
def world_getWinTimer(world):
    return world[2]
def world_setWinTimer(world, x):
    world[2] = x
def world_setWinningPlayer(world, winner):
    world[3] = winner
def world_getWinningPlayer(world):
    return world[3]
def world_isGameOver(world):
    return world_getWinTimer(world) > 0
def world_winPlayer(world, player):
    world_setWinningPlayer(world, player)
    world_setWinTimer(world, 1)
#Return: True, wenn beide gleichzeitig sterben (unentschieden), ein Spielerobjekt, falls nur einer stirbt oder False, falls das Spiel noch läuft (= noch niemand tot ist)
def world_getWinner(world):
    winner = True
    for player in world_getPlayers(world):
        if player_isAlive(player):
            if winner == True:
                winner = player
            else:
                return False
    return winner
#startet das Spiel neu, indem es das alte World-Objekt mit einem neuen ersetzt
def restartWorld():
    global world
    world = world_createStandard()
#Liste aller aktuellen Bomben/explosionen
def world_getBombs(world):
    return world[1]
#erstellt eine Bombe auf der Stelle
def world_placeBomb(world, x, y):
    bomb = bomb_create(world, x, y)
    bombs = world_getBombs(world).append(bomb)      
#spielerarray
def world_getPlayers(world):
    return world[0]
def world_getPlayerA(world):
    return world_getPlayers(world)[0]
def world_getPlayerB(world):
    return world_getPlayers(world)[1]
#stellt fest, welche Nummerierung ein Objekt in einer Liste hat
def indexOf(obj, objList):
    index = 0
    for x in objList:
        if obj == x:
            return index
        index = index + 1
    return -1
#zeichnet Spieler, Bomben und Lebens- und Siegesanzeige
def world_render(world, canvas):
    global fenster
    for bomb in world_getBombs(world):
        bomb_render(bomb, canvas)
    for player in world_getPlayers(world):
        player_render(player, canvas)
    #zeigt an, wer gewonnen hat (falls schon wer gewonnen hat)
    if world_isGameOver(world):
        winningPlayer = world_getWinningPlayer(world)

        #unentschieden
        if winningPlayer == True:
            stringus = "Unentschieden! Niemand gewinnt!"
        #falls der Code kaputt ist und das hier irgendwie false ist, obwohl das eigentlich nicht sein kann
        elif winningPlayer == False:
            stringus = "Alle verlieren!"
        #der Sieger gewinnt!
        else:
            stringus = "Spieler " + str(indexOf(winningPlayer, world_getPlayers(world))+1)+ " gewinnt!"
        
        
        canvas.create_text(fensterX/2, 25, text=stringus, fill="green", font=("Arial", 24))
#tick-Methode der Welt; tickt Spieler und Bomben, falls noch niemand gewonnen hat und falls doch, zählt es die Zeit, bis das Spiel neu startet. Diese Methode wird jeden Tick in der gameloop ausgeführt
def world_tick(world):
    global winPauseTime
    
    if world_isGameOver(world) != True:
        
        for player in world_getPlayers(world):
            player_tick(player)
        
        for bomb in world_getBombs(world):
            bomb_tick(bomb)
        world_cleanBombs(world)

        winner = world_getWinner(world)
        if winner != False:
            world_winPlayer(world, winner)
    else:
        world_setWinTimer(world,  world_getWinTimer(world)+1)
        if world_getWinTimer(world) > winPauseTime:
            restartWorld()
#Bomben, die schon explodiert sind, werden aus der Liste gelöscht
def world_cleanBombs(world):
    bombs = world_getBombs(world)
    bombsThatNeedToGo = []
    for bomb in bombs:
        if bomb_isFinished(bomb):
            bombsThatNeedToGo.append(bomb)
    for bomb in bombsThatNeedToGo:
        bombs.remove(bomb)

##Player
#gibt ein Spielerobjekt/-array
def player_create(spawnX, spawnY, avatar):
    global playerMaxHealth
    #Spielerobjekt Syntax: [X-Position, Y-Position, X-Velocity, Y-Velocity, X-Richting, Y-Richtung, (6)up, down, right, left] (X/Y-Richtung ist die Richtung, in die gerade gesteuert wird)
    return [spawnX, spawnY, 0.0, 0.0, False, False, False, False, playerMaxHealth, avatar, 0]
#das gibt das zu rendernde Bild zurück vom Spieler
def player_getPicture(player):
    return player[9]
#getter und setter für Leben des Spielers
def player_getHealth(player):
    return player[8]
def player_setHealth(player, x):
    player[8] = x
#fügt dem Spieler x Schaden hinzu
class Player:
    def __init__(self, dmg, hp):
        self.hp = hp
        self.dmg = dmg
        self.bestellliste = []
    
    def add_bestellung(self, bestellung):
        self.bestellliste.append(bestellung)


    def reduceHealth(self, damage_amount):
        self.hp = self.hp - damage_amount
    


p1 = Player(1, 234590)
p2 = Player(145, 1)

p1.reduceHealth(8)



def player_damage(player, x):
    player_setHealth(player, player_getHealth(player)-x)
#tötet den Spieler und leitet die Siegessequenz für den anderen Spieler ein
def player_isAlive(player):
    if player_getHealth(player) > 1:
        return True
    else:
        return False
#bomben cooldown
def player_getBombCooldown(player):
    return player[10]
def player_setBombCooldown(player, x):
    player[10] = x
#Methode, womit der Spieler in/unter sich eine Bombe setzt
def player_placeBomb(player):
    if player_getBombCooldown(player) == 0:
       world_placeBomb(world, player_getPosX(player), player_getPosY(player))
       player_setBombCooldown(player, bombCooldown)
#getter und setter für Position
def player_getPosX(player):
    return player[0]
def player_getPosY(player):
    return player[1]
def player_setPosX(player, x):
    player[0] = x
def player_setPosY(player, y):
    player[1] = y
#getter und setter für Velocity
def player_getVelocityX(player):
    return player[2]
def player_getVelocityY(player):
    return player[3]
def player_setVelocityX(player, x):
    player[2] = x
def player_setVelocityY(player, y):
    player[3] = y
#getter und setter, die dazu da sind, festzustellen, wo der Spieler gerade hinsteuert
def player_getHoldingUp(player):
    return player[4]
def player_getHoldingDown(player):
    return player[5]
def player_getHoldingRight(player):
    return player[6]
def player_getHoldingLeft(player):
    return player[7]
def player_setHoldingUp(player, x):
    player[4] = x
def player_setHoldingDown(player, x):
    player[5] = x
def player_setHoldingRight(player, x):
    player[6] = x
def player_setHoldingLeft(player, x):
    player[7] = x
#Direction
#die Direction ist ein int Wert von -1 bis 1: -1 = links/oben, 0 = keine Richtung, 1 = rechts/unten
def player_getDirectionX(player):
    x = 0
    if player_getHoldingRight(player):
        x = x + 1
    if player_getHoldingLeft(player):
        x = x - 1
    return x
def player_getDirectionY(player):
    x = 0
    if player_getHoldingUp(player):
        x = x - 1
    if player_getHoldingDown(player):
        x = x + 1
    return x
def player_setDirectionX(player, x):
    player[4] = x
def player_setDirectionY(player, y):
    player[5] = y
#setzt die X- und Y-Position des Spielers
def player_setPos(player, x, y):
    player[0] = x
    player[1] = y
#Funktion, die den Spieler in beide Richtungen bewegt; berücksichtigt Spielfeld-Grenze
def player_move(player, x, y):
    global fensterX, canvasY, fensterScoreSpace
    finalPosX = player_getPosX(player)+x
    finalPosY = player_getPosY(player)+y
    if finalPosX < 0:
        finalPosX = 0
        player_setVelocityX(player, 0)
    elif finalPosX > fensterX:
        finalPosX = fensterX
        player_setVelocityX(player, 0)
    if finalPosY < 50:
        finalPosY = 50
        player_setVelocityY(player, 0)
    elif finalPosY > canvasY+fensterScoreSpace:
        finalPosY = canvasY+fensterScoreSpace
        player_setVelocityY(player, 0)
    player_setPos(player, finalPosX, finalPosY)
#berechnet velocity
def player_updateVelocity(player):
    global velocityIncrease, velocityTickMultiplier
    dirX = player_getDirectionX(player)
    dirY = player_getDirectionY(player)
    currentVX = player_getVelocityX(player)
    currentVY = player_getVelocityY(player)
    finalVX = currentVX
    finalVY = currentVY
    if dirX != 0:
        finalVX = currentVX + velocityIncrease*dirX
    finalVX = finalVX*velocityTickMultiplier
    if dirY != 0:
        finalVY = currentVY + velocityIncrease*dirY
    finalVY = finalVY*velocityTickMultiplier
    player_setVelocityX(player, finalVX)
    player_setVelocityY(player, finalVY)
#berechnet Position vom Spieler abhängig von der Velocity
def player_updatePos(player):
    player_updateVelocity(player)
    x = player_getVelocityX(player)
    y = player_getVelocityY(player)
    player_move(player, x, y)
def player_render(player, canvas):
    #zeichnet das Spielerbild
    canvas.create_image(player_getPosX(player)-playerSize/2, player_getPosY(player)-playerSize/2, image=player_getPicture(player), anchor=NW)
    playerHealth = player_getHealth(player)
    #zeigt die Leben der Spieler (auf ihnen drauf) an
    color = "green"
    if playerHealth < playerMaxHealth*0.75:
        color = "orange"
    if playerHealth < playerMaxHealth*0.25:
        color = "red"
    
    canvas.create_text(player_getPosX(player), player_getPosY(player)-playerSize, text=str(player_getHealth(player)), font=("Arial", 16), fill=color)
    
#tick-Funktion des Spielers; sorgt für Bewegung & Bombencooldown
def player_tick(player):
    player_updatePos(player)
    currentCooldown = player_getBombCooldown(player)
    if currentCooldown > 0:
        player_setBombCooldown(player, currentCooldown-1)


##Bombendinge
#gibt ein Bombenobjekt/-array
def bomb_create(world, x, y):
    return [world, x, y, 0]
#getter und setter für Bombe (Position XY; verstrichene Zeit; Welt, in der sie sich befindet)
def bomb_getLifetime(bomb):
    return bomb[3]
def bomb_setLifetime(bomb, x):
    bomb[3] = x
def bomb_getWorld(bomb):
    return bomb[0]
def bomb_getPosX(bomb):
    return bomb[1]
def bomb_getPosY(bomb):
    return bomb[2]
#tick-Funktion für die Bombe; zählt eigentlich nur, wie lange sie schon da ist und ob sie jetzt explodieren soll und so
def bomb_tick(bomb):
    bomb_setLifetime(bomb, bomb_getLifetime(bomb)+1)
    if bomb_isExplodingRightNow(bomb):
        bomb_explode(bomb)
#return True, falls die Bombe da ist, aber noch nicht explodiert ist
def bomb_isFusing(bomb):
    global bomb_fuseTime
    return bomb_getLifetime(bomb) < bomb_fuseTime
#return True, falls genau jetzt der Tick ist, in welchem Spieler in der Umgebung Schaden kriegen
def bomb_isExplodingRightNow(bomb):
    global bomb_fuseTime
    return bomb_getLifetime(bomb) == bomb_fuseTime
#return True, falls die Bombe gerade explodiert (bzw. das Bild angezeigt werden soll)
def bomb_isExploding(bomb):
    global bomb_fuseTime, bomb_explosionTime
    return bomb_getLifetime(bomb) >= bomb_fuseTime and bomb_getLifetime(bomb) < bomb_fuseTime + bomb_explosionTime
#return True, falls die Bombe bereits explodiert ist
def bomb_isFinished(bomb):
    global bomb_fuseTime, bomb_explosionTime
    return bomb_getLifetime(bomb) > bomb_explosionTime + bomb_fuseTime
#zeichnet die Bombe/Explosion aufs Canvas
def bomb_render(bomb, canvas):
    if bomb_isFusing(bomb):
        canvas.create_image(bomb_getPosX(bomb)-bombSize/2, bomb_getPosY(bomb)-bombSize/2, image=bombFusingImg, anchor=NW)
    elif bomb_isExploding(bomb):
        canvas.create_image(bomb_getPosX(bomb)-bombExplosionSize, bomb_getPosY(bomb)-bombExplosionSize, image=bombExplosionImg, anchor=NW)
#Berechnet die Distanz der Explosion zum Spieler (mit einem Kreis & Radius etc., die Explosion ist natürlich nicht viereckig) und teilt dementsprechend Schaden aus (auf alle Spieler)
def bomb_explode(bomb):
    global bombExplosionSize
    players = world_getPlayers(bomb_getWorld(bomb))
    for player in players:
        playerX = player_getPosX(player)
        playerY = player_getPosY(player)
        bombX = bomb_getPosX(bomb)
        bombY = bomb_getPosY(bomb)
        xDistance = playerX-bombX
        if xDistance < 0:
            xDistace = xDistance*(-1)
        yDistance = playerY-bombY
        if yDistance < 0:
            yDistace = yDistance*(-1)
        distance = math.sqrt(xDistance*xDistance+yDistance*yDistance) #(ein Hoch auf Pythagoras!)
        #gibt dem Spieler Schaden abhängig von der Distanz zur Mitte der Explosion
        if distance <= bombExplosionSize:
            if distance > bombExplosionSize/3:
                player_damage(player, 35)
            elif distance > bombExplosionSize/2:
                player_damage(player, 70)
            else:
                player_damage(player, 100)


#Tastenfunktionen
#(dafür 3 Stück, damit man unterscheiden kann, wann gedrückt und losgelassen wird (ohne das geht die Steuerung nicht))
def doButton(event, h):
    global world
    key = event.keysym
    A = world_getPlayerA(world)
    B = world_getPlayerB(world)
    if key == "w":
        player_setHoldingUp(A, h)
    elif key == "s":
        player_setHoldingDown(A, h)
    elif key == "a":
        player_setHoldingLeft(A, h)
    elif key == "d":
        player_setHoldingRight(A, h)
    elif key == "Up":
        player_setHoldingUp(B, h)
    elif key == "Down":
        player_setHoldingDown(B, h)
    elif key == "Left":
        player_setHoldingLeft(B, h)
    elif key == "Right":
        player_setHoldingRight(B, h)


def buttonDown(event):
    global world
    doButton(event, True)
    key = event.keysym
    players = world_getPlayers(world)
    #bombentasten
    if key == "space":
        player_placeBomb(players[0])
    elif key == "Return" or key == "Insert" or key == "0" or key == "Control_R" or key == "less":
    #so viele Tasten für den rechten Spieler (B), damit dieser auch ja keinen Nachteil hat, weil die Bombentaste zu weit weg ist, weil gefühlt jede Tastatur die Tasten komplett anders anordnet.
        player_placeBomb(players[1])
    
def buttonUp(event):
    doButton(event, False)






#Fenster
fenster = Tk()
fenster.title("SpeedBomber")
fenster.geometry(str(fensterX)+"x"+str(fensterY))

canvas = Canvas(fenster, width=fensterX, height=fensterY, bg="white")
canvas.place(x=0, y=0)

canvas.bind_all("<Key>", buttonDown)
canvas.bind_all("<KeyRelease>", buttonUp)

#Bilder
bombExplosionImg = PhotoImage(file="bombe_exploding.png")
bombFusingImg = PhotoImage(file="bombe_fusing.png")
playerImg = PhotoImage(file="spielerfigur.png")
playerImg2 = PhotoImage(file="spielerfigur2.png")
#World-Objekt
world = world_createStandard()
#Grösen
playerSize = playerImg.width() #Größe des Spielers in Pixeln
bombSize = bombFusingImg.width() #größe der Bombe
bombExplosionSize = bombExplosionImg.width()/2 #Radius der Explosion

#gameloop (30 ticks pro Sekunde (und FPS))
while True:
    canvas.delete("all")
    world_render(world, canvas)
    world_tick(world)

    
    canvas.update()
    sleep(1/30)
    
fenster.mainloop()

