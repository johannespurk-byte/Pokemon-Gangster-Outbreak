CeladonCity_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, CeladonCity_OnTransition
	.byte 0

CeladonCity_OnTransition::
	setworldmapflag FLAG_WORLD_MAP_CELADON_CITY
	end

CeladonCity_EventScript_LittleGirl::
	msgbox CeladonCity_Text_GotMyKoffingInCinnabar, MSGBOX_NPC
	end

CeladonCity_EventScript_OldMan1::
	lock
	msgbox CeladonCity_Text_GymIsGreatFullOfWomen
	release
	end

CeladonCity_EventScript_Woman::
	msgbox CeladonCity_Text_GameCornerIsBadForCitysImage, MSGBOX_NPC
	end

CeladonCity_EventScript_OldMan2::
	msgbox CeladonCity_Text_BlewItAllAtSlots, MSGBOX_NPC
	end

CeladonCity_EventScript_SoftboiledTutor::
	goto EventScript_SoftboiledTutor
	end

CeladonCity_EventScript_FatMan::
	lock
	faceplayer
	msgbox CeladonCity_Text_MyTrustedPalPoliwrath
	closemessage
	applymovement LOCALID_CELADON_FAT_MAN, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

CeladonCity_EventScript_Poliwrath::
	lock
	faceplayer
	waitse
	playmoncry SPECIES_POLIWRATH, CRY_MODE_NORMAL
	msgbox CeladonCity_Text_Poliwrath
	closemessage
	waitmoncry
	applymovement LOCALID_CELADON_POLIWRATH, Common_Movement_FaceOriginalDirection
	waitmovement 0
	release
	end

CeladonCity_EventScript_RocketGrunt1::
	msgbox CeladonCity_Text_KeepOutOfTeamRocketsWay, MSGBOX_NPC
	end

CeladonCity_EventScript_RocketGrunt2::
	msgbox CeladonCity_Text_GetLostOrIllPunchYou, MSGBOX_NPC
	end

CeladonCity_EventScript_Boy::
	msgbox CeladonCity_Text_ScaldedTongueOnTea, MSGBOX_NPC
	end

CeladonCity_EventScript_SilphCoScientist::
	msgbox CeladonCity_Text_SomeoneStoleSilphScope, MSGBOX_NPC
	end

CeladonCity_EventScript_TrainerTips1::
	msgbox CeladonCity_Text_ExplainXAccuracyDireHit, MSGBOX_SIGN
	end

CeladonCity_EventScript_CitySign::
	msgbox CeladonCity_Text_CitySign, MSGBOX_SIGN
	end

CeladonCity_EventScript_GymSign::
	lockall
	famechecker FAMECHECKER_ERIKA, 0
	msgbox CeladonCity_Text_GymSign
	releaseall
	end

CeladonCity_EventScript_MansionSign::
	msgbox CeladonCity_Text_MansionSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_DeptStoreSign::
	msgbox CeladonCity_Text_DeptStoreSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_TrainerTips2::
	msgbox CeladonCity_Text_GuardSpecProtectsFromStatus, MSGBOX_SIGN
	end

CeladonCity_EventScript_PrizeExchangeSign::
	msgbox CeladonCity_Text_PrizeExchangeSign, MSGBOX_SIGN
	end

CeladonCity_EventScript_GameCornerSign::
	msgbox CeladonCity_Text_GameCornerSign, MSGBOX_SIGN
	end

CeladonCity_Text_GotMyKoffingInCinnabar::
	.string "I got my KOFFING in GALAXY ISLE.\p"
	.string "It's nice, but it breathes poison\n"
	.string "on anyone in a gang jacket.$"

CeladonCity_Text_GymIsGreatFullOfWomen::
	.string "TEAM AQUA and TEAM MAGMA share\n"
	.string "the GYM.\p"
	.string "They fight about it every single\n"
	.string "day!$"

CeladonCity_Text_GameCornerIsBadForCitysImage::
	.string "CLASH CITY used to be beautiful.\p"
	.string "Now it's AQUA on one side, MAGMA\n"
	.string "on the other, and ROCKET slots in\p"
	.string "the middle.$"

CeladonCity_Text_BlewItAllAtSlots::
	.string "Moan… I blew it all at the slots!\p"
	.string "The ROCKETS rig them, everybody\n"
	.string "knows!$"

CeladonCity_Text_MyTrustedPalPoliwrath::
	.string "This is my trusted pal, POLIWRATH.\p"
	.string "It evolved with a WATER STONE.\n"
	.string "AQUA wanted to buy it. I said no.$"

CeladonCity_Text_Poliwrath::
	.string "POLIWRATH: Ribi ribit!$"

CeladonCity_Text_GetLostOrIllPunchYou::
	.string "What are you staring at?\p"
	.string "I'm MAGMA. Get lost, or I'll punch\n"
	.string "you.$"

CeladonCity_Text_KeepOutOfTeamRocketsWay::
	.string "Keep out of everybody's way here.\n"
	.string "AQUA, MAGMA, ROCKET… pick one and\p"
	.string "pray.$"

CeladonCity_Text_ExplainXAccuracyDireHit::
	.string "TRAINER TIPS\p"
	.string "X ACCURACY boosts the accuracy of\n"
	.string "techniques.\p"
	.string "DIRE HIT jacks up the likelihood\n"
	.string "of critical hits.\p"
	.string "Get your items at the CLASH CITY\n"
	.string "DEPT. STORE!$"

CeladonCity_Text_CitySign::
	.string "CLASH CITY\p"
	.string "Half Blue, Half Red. Pick a Side.$"

CeladonCity_Text_GymSign::
	.string "CLASH CITY POKéMON GYM\p"
	.string "BOSSES: ARCHIE and MAXIE - AQUA\n"
	.string "and MAGMA$"

CeladonCity_Text_MansionSign::
	.string "CLASH CITY MANSION$"

CeladonCity_Text_DeptStoreSign::
	.string "Find what's left at the CLASH CITY\n"
	.string "DEPT. STORE!$"

CeladonCity_Text_GuardSpecProtectsFromStatus::
	.string "TRAINER TIPS\p"
	.string "GUARD SPEC. protects POKéMON\n"
	.string "from status-reduction moves during\l"
	.string "battle.\p"
	.string "Get your items at the\n"
	.string "CLASH CITY DEPT. STORE!$"

CeladonCity_Text_PrizeExchangeSign::
	.string "COINS exchanged for prizes!\n"
	.string "PRIZE EXCHANGE$"

CeladonCity_Text_GameCornerSign::
	.string "ROCKET GAME CORNER\p"
	.string "Everybody Loses. We Win.$"

CeladonCity_Text_ScaldedTongueOnTea::
	.string "Aaaagh, ow… I scalded my tongue!\p"
	.string "An old lady in the MANSION gave me\n"
	.string "TEA.\p"
	.string "It was boiling hot! Hotter than\n"
	.string "MAGMA's temper!$"

Text_SoftboiledTeach::
	.string "Hello, there!\p"
	.string "I've seen you about, but I never\n"
	.string "had a chance to chat.\p"
	.string "It must be good luck that brought\n"
	.string "us together finally.\p"
	.string "I'd like to celebrate by teaching\n"
	.string "you the move SOFTBOILED.$"

Text_SoftboiledDeclined::
	.string "I'll always be keeping an eye out\n"
	.string "for you.\p"
	.string "I hope we can chat again.$"

Text_SoftboiledWhichMon::
	.string "So, who's the POKéMON that gets\n"
	.string "the chance to learn SOFTBOILED?$"

Text_SoftboiledTaught::
	.string "I wish you the best of luck!$"

CeladonCity_Text_SomeoneStoleSilphScope::
	.string "Oh, what am I to do…\p"
	.string "Someone stole our SILPH SCOPE.\p"
	.string "The thief came running this way,\n"
	.string "I'm sure of it.\p"
	.string "But I lost sight of him!\n"
	.string "Where'd he go?$"

