.equ HELIX_FOSSIL, 1
.equ DOME_FOSSIL,  2
.equ OLD_AMBER,    3

CinnabarIsland_PokemonLab_ExperimentRoom_Frlg_MapScripts::
	.byte 0

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_Garett::
	lock
	faceplayer
	setvar VAR_0x8008, INGAME_TRADE_SEEL
	call EventScript_GetInGameTradeSpeciesInfo
	goto_if_set FLAG_DID_SEELOR_TRADE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_AlreadyTraded
	msgbox Trade_Text_LookingForMonWannaTradeForMon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DeclineTrade
	call EventScript_ChooseMonForInGameTrade
	goto_if_ge VAR_0x8004, PARTY_SIZE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DeclineTrade
	call EventScript_GetInGameTradeSpecies
	goto_if_ne VAR_RESULT, VAR_0x8009, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NotRequestedMon
	call EventScript_DoInGameTrade
	msgbox Trade_Text_HeyThanks
	setflag FLAG_DID_SEELOR_TRADE
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DeclineTrade::
	msgbox Trade_Text_AwwOhWell
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NotRequestedMon::
	bufferspeciesname STR_VAR_1, VAR_0x8009
	msgbox Trade_Text_WhatThatsNoMon
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_AlreadyTraded::
	msgbox Trade_Text_IsntMyOldMonGreat
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_FossilScientist::
	lock
	faceplayer
	setvar VAR_RESULT, FALSE
	@ Gangster Outbreak: fossils can be bought in PEWTER, so any fossil in the bag can be revived, every time
	goto_if_eq VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE, 2, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_GiveRevivedMon
	goto_if_eq VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE, 1, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_FossilStillReviving
	@ Gangster Outbreak: every fossil from Gen 1 to 6 can be revived (src/gang_fossils.c)
	special GangFossils_CountInBag
	goto_if_eq VAR_RESULT, 0, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NoFossil
	message CinnabarIsland_PokemonLab_ExperimentRoom_Text_HaveYouAFossilForMe
	waitmessage
	checkitem ITEM_HELIX_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil1
	checkitem ITEM_DOME_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil2
	checkitem ITEM_OLD_AMBER
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil3
	checkitem ITEM_ROOT_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil4
	checkitem ITEM_CLAW_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil5
	checkitem ITEM_SKULL_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil6
	checkitem ITEM_ARMOR_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil7
	checkitem ITEM_COVER_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil8
	checkitem ITEM_PLUME_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil9
	checkitem ITEM_JAW_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil10
	checkitem ITEM_SAIL_FOSSIL
	call_if_eq VAR_RESULT, TRUE, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil11
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Cancel, 99
	dynmultistack 0, 0, FALSE, 6, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	goto_if_eq VAR_RESULT, MULTI_B_PRESSED, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DontShowFossil
	goto_if_eq VAR_RESULT, 99, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DontShowFossil
	goto CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_ShowFossil
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NoFossil::
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_HaveYouAFossilForMe
	goto CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DontShowFossil
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil1::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil1, 1
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil2::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil2, 2
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil3::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil3, 3
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil4::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil4, 4
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil5::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil5, 5
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil6::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil6, 6
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil7::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil7, 7
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil8::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil8, 8
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil9::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil9, 9
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil10::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil10, 10
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_PushFossil11::
	dynmultipush CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil11, 11
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_ShowFossil::
	copyvar VAR_0x8004, VAR_RESULT
	special GangFossils_Info
	bufferspeciesname STR_VAR_1, VAR_0x8005
	bufferitemname STR_VAR_2, VAR_0x8006
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_ThatFossilIsOfMonMakeItLiveAgain, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DeclineReviveFossil
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_HandedFossilToWeirdDoctor
	textcolor NPC_TEXT_COLOR_MALE
	removeitem VAR_0x8006
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_TakesTimeGoForWalk
	setvar VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE, 1
	copyvar VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_WHICH_FOSSIL, VAR_0x8004
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DontShowFossil::
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_NoIsTooBad
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_DeclineReviveFossil::
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_YouComeAgain
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_FossilStillReviving::
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_TakesTimeGoForWalk
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_GiveRevivedMon::
	copyvar VAR_0x8004, VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_WHICH_FOSSIL
	special GangFossils_Info
	copyvar VAR_TEMP_1, VAR_0x8005
	bufferspeciesname STR_VAR_1, VAR_0x8005
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_FossilMonBackToLife
	givemon VAR_TEMP_1, 5
	goto_if_eq VAR_RESULT, 2, Common_EventScript_NoMoreRoomForPokemon
	call_if_eq VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_WHICH_FOSSIL, HELIX_FOSSIL, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedHelix
	call_if_eq VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_WHICH_FOSSIL, DOME_FOSSIL, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedDome
	call_if_eq VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_WHICH_FOSSIL, OLD_AMBER, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedAmber
	goto_if_eq VAR_RESULT, 0, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NicknameMonParty
	goto_if_eq VAR_RESULT, 1, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NicknameMonPC
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedHelix::
	setflag FLAG_REVIVED_HELIX
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedDome::
	setflag FLAG_REVIVED_DOME
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_SetRevivedAmber::
	setflag FLAG_REVIVED_AMBER
	return

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NicknameMonParty::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message CinnabarIsland_PokemonLab_ExperimentRoom_Text_ReceivedMonFromDoctor
	waitmessage
	waitfanfare
	setvar VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE, 0
	msgbox gText_NicknameThisPokemon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_EndGiveMon
	call Common_EventScript_GetGiftMonPartySlot
	call Common_EventScript_NameReceivedPartyMon
	goto CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_EndGiveMon
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_NicknameMonPC::
	textcolor NPC_TEXT_COLOR_NEUTRAL
	playfanfare MUS_LEVEL_UP
	message CinnabarIsland_PokemonLab_ExperimentRoom_Text_ReceivedMonFromDoctor
	waitmessage
	waitfanfare
	setvar VAR_MAP_SCENE_CINNABAR_ISLAND_POKEMON_LAB_EXPERIMENT_ROOM_REVIVE_STATE, 0
	msgbox gText_NicknameThisPokemon, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_MonSentToPC
	call Common_EventScript_NameReceivedBoxMon
	goto CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_MonSentToPC
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_MonSentToPC::
	call Common_EventScript_TransferredToPC
	goto CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_EndGiveMon
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_EndGiveMon::
	release
	end

CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_RevivedAllFossils::
	msgbox CinnabarIsland_PokemonLab_ExperimentRoom_Text_YouComeAgain
	release
	end

Text_MetronomeTeach::
	.string "Tch-tch-tch!\n"
	.string "I'll teach you a nifty move.\p"
	.string "Teach it to a POKéMON, and watch\n"
	.string "the fun unfold!\p"
	.string "It's a move called METRONOME.\n"
	.string "Does it strike your fancy?$"

Text_MetronomeDeclined::
	.string "I tell you, it's a lot of fun!$"

Text_MetronomeWhichMon::
	.string "Okay!\n"
	.string "Which POKéMON should I teach?$"

Text_MetronomeTaught::
	.string "Tch-tch-tch!\n"
	.string "That's the sound of a METRONOME.\p"
	.string "It tweaks your POKéMON's brain into\n"
	.string "using moves it doesn't even know.$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_HaveYouAFossilForMe::
	.string "Hiya!\p"
	.string "I am important doctor. Very\n"
	.string "important. GALACTIC wants me,\p"
	.string "PLASMA wants me…\p"
	.string "I study rare POKéMON fossils. All\n"
	.string "the time.\p"
	.string "You! Have you a fossil for me?$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_NoIsTooBad::
	.string "No!\n"
	.string "Is too bad!$"

@ Unused
CinnabarIsland_PokemonLab_ExperimentRoom_Text_TakesTimeGoForWalkJP::
	.string "ちょっと　じかん　かかるよ！\p"
	.string "そこらへんを　すこし\n"
	.string "ブラブラ　してくると　よろしー！$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_FossilMonBackToLife::
	.string "You late. Where were you?\p"
	.string "Your fossil is back to life! It was\n"
	.string "{STR_VAR_1} like I think!$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_ReceivedMonFromDoctor::
	.string "{PLAYER} received the {STR_VAR_1}\n"
	.string "from the doctor.$"

@ Unused
CinnabarIsland_PokemonLab_ExperimentRoom_Text_NoRoomForPokemon::
	.string "ポケモン　いっぱいで　もてないね！$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_ThatFossilIsOfMonMakeItLiveAgain::
	.string "Oh! That is {STR_VAR_2}, it is!\p"
	.string "Fossil of {STR_VAR_1}, a POKéMON\n"
	.string "that is extinct!\p"
	.string "My machine make it live again! Not\n"
	.string "for gangs. For you!$"

@ TODO: Resolve text dump error below?
CinnabarIsland_PokemonLab_ExperimentRoom_Text_HandedFossilToWeirdDoctor::
	.string "So!\n"
	.string "You hurry and give me that!\p"
	.string "{FONT_NORMAL}{PLAYER} handed over the\n"
	.string "{STR_VAR_2} to the weird doctor.$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_TakesTimeGoForWalk::
	.string "I take a little time! You go for\n"
	.string "walk! Avoid GALACTIC!$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_YouComeAgain::
	.string "Aiyah!\n"
	.string "You come again!$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil1::
	.string "HELIX FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil2::
	.string "DOME FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil3::
	.string "OLD AMBER$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil4::
	.string "ROOT FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil5::
	.string "CLAW FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil6::
	.string "SKULL FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil7::
	.string "ARMOR FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil8::
	.string "COVER FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil9::
	.string "PLUME FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil10::
	.string "JAW FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Fossil11::
	.string "SAIL FOSSIL$"

CinnabarIsland_PokemonLab_ExperimentRoom_Text_Cancel::
	.string "CANCEL$"
