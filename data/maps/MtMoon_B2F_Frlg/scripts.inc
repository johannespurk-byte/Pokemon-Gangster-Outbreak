MtMoon_B2F_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, MtMoon_B2F_OnTransition
	.byte 0

MtMoon_B2F_OnTransition::
	call_if_unset FLAG_GOT_FOSSIL_FROM_MT_MOON, MtMoon_B2F_EventScript_ShowFossils
	end

MtMoon_B2F_EventScript_ShowFossils::
	clearflag FLAG_HIDE_DOME_FOSSIL
	clearflag FLAG_HIDE_HELIX_FOSSIL
	return

MtMoon_B2F_EventScript_MiguelTrigger::
	lockall
	applymovement LOCALID_MIGUEL, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	call MtMoon_B2F_EventScript_BattleMiguel
	releaseall
	end

MtMoon_B2F_EventScript_Miguel::
	lock
	faceplayer
	goto_if_set FLAG_GOT_FOSSIL_FROM_MT_MOON, MtMoon_B2F_EventScript_MiguelFossilPicked
	goto_if_defeated TRAINER_SUPER_NERD_MIGUEL, MtMoon_B2F_EventScript_MiguelGoPickFossil
	call MtMoon_B2F_EventScript_BattleMiguel
	release
	end

MtMoon_B2F_EventScript_BattleMiguel::
	textcolor NPC_TEXT_COLOR_MALE
	message MtMoon_B2F_Text_MiguelIntro
	waitmessage
	playbgm MUS_RG_ENCOUNTER_GYM_LEADER, 0
	waitbuttonpress
	setvar VAR_LAST_TALKED, LOCALID_MIGUEL
	trainerbattle_no_intro TRAINER_SUPER_NERD_MIGUEL, MtMoon_B2F_Text_MiguelDefeat
	setvar VAR_MAP_SCENE_MT_MOON_B2F, 1
	msgbox MtMoon_B2F_Text_WellEachTakeAFossil
	return

MtMoon_B2F_EventScript_MiguelFossilPicked::
	msgbox MtMoon_B2F_Text_LabOnCinnabarRegeneratesFossils
	release
	end

MtMoon_B2F_EventScript_MiguelGoPickFossil::
	msgbox MtMoon_B2F_Text_WellEachTakeAFossil
	release
	end

MtMoon_B2F_EventScript_DomeFossil::
	lock
	faceplayer
	@ Gangster Outbreak: which fossils lie here is random per save file (src/gang_fossils.c)
	special GangFossils_MtMoonPair
	bufferitemname STR_VAR_1, VAR_0x8004
	msgbox MtMoon_B2F_Text_YouWantDomeFossil, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_DontTakeFossil
	removeobject LOCALID_DOME_FOSSIL
	special GangFossils_MtMoonPair
	bufferitemname STR_VAR_1, VAR_0x8004
	giveitem_msg MtMoon_B2F_Text_ObtainedDomeFossil, VAR_0x8004, 1, MUS_RG_OBTAIN_KEY_ITEM
	closemessage
	delay 10
	applymovement LOCALID_MIGUEL, MtMoon_B2F_Movement_MiguelToHelixFossil
	waitmovement 0
	copyobjectxytoperm LOCALID_MIGUEL
	textcolor NPC_TEXT_COLOR_MALE
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message MtMoon_B2F_Text_ThenThisFossilIsMine
	waitmessage
	waitfanfare
	removeobject LOCALID_HELIX_FOSSIL
	setflag FLAG_GOT_DOME_FOSSIL
	setflag FLAG_GOT_FOSSIL_FROM_MT_MOON
	release
	end

MtMoon_B2F_Movement_MiguelToHelixFossil::
	walk_right
	walk_up
	walk_up
	walk_up
	step_end

MtMoon_B2F_EventScript_HelixFossil::
	lock
	faceplayer
	special GangFossils_MtMoonPair
	bufferitemname STR_VAR_1, VAR_0x8005
	msgbox MtMoon_B2F_Text_YouWantHelixFossil, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, MtMoon_B2F_EventScript_DontTakeFossil
	removeobject LOCALID_HELIX_FOSSIL
	special GangFossils_MtMoonPair
	bufferitemname STR_VAR_1, VAR_0x8005
	giveitem_msg MtMoon_B2F_Text_ObtainedHelixFossil, VAR_0x8005, 1, MUS_RG_OBTAIN_KEY_ITEM
	closemessage
	delay 10
	applymovement LOCALID_MIGUEL, MtMoon_B2F_Movement_MiguelToDomeFossil
	waitmovement 0
	copyobjectxytoperm LOCALID_MIGUEL
	textcolor NPC_TEXT_COLOR_MALE
	playfanfare MUS_RG_OBTAIN_KEY_ITEM
	message MtMoon_B2F_Text_ThenThisFossilIsMine
	waitmessage
	waitfanfare
	removeobject LOCALID_DOME_FOSSIL
	setflag FLAG_GOT_HELIX_FOSSIL
	setflag FLAG_GOT_FOSSIL_FROM_MT_MOON
	release
	end

MtMoon_B2F_EventScript_DontTakeFossil::
	release
	end

MtMoon_B2F_Movement_MiguelToDomeFossil::
	walk_up
	walk_up
	walk_up
	step_end

MtMoon_B2F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT, MtMoon_B2F_Text_Grunt1Intro, MtMoon_B2F_Text_Grunt1Defeat
	msgbox MtMoon_B2F_Text_Grunt1PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_2, MtMoon_B2F_Text_Grunt2Intro, MtMoon_B2F_Text_Grunt2Defeat
	msgbox MtMoon_B2F_Text_Grunt2PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt3::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_3, MtMoon_B2F_Text_Grunt3Intro, MtMoon_B2F_Text_Grunt3Defeat
	msgbox MtMoon_B2F_Text_Grunt3PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_EventScript_Grunt4::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_4, MtMoon_B2F_Text_Grunt4Intro, MtMoon_B2F_Text_Grunt4Defeat
	msgbox MtMoon_B2F_Text_Grunt4PostBattle, MSGBOX_AUTOCLOSE
	end

MtMoon_B2F_Text_MiguelIntro::
	.string "Hey, stop! I found these fossils\n"
	.string "first!\p"
	.string "TEAM YELL pays good money for\n"
	.string "them!$"

MtMoon_B2F_Text_MiguelDefeat::
	.string "Okay! I'll share!$"

MtMoon_B2F_Text_WellEachTakeAFossil::
	.string "We'll each take a fossil! No being\n"
	.string "greedy! That's TEAM YELL's job!$"

MtMoon_B2F_Text_ThenThisFossilIsMine::
	.string "All right. Then this fossil is mine!\n"
	.string "Before the dealers in YELL TOWN get\p"
	.string "it!$"

MtMoon_B2F_Text_LabOnCinnabarRegeneratesFossils::
	.string "Far away, on GALAXY ISLE,\n"
	.string "there's a LAB that brings fossils\p"
	.string "back to life.\p"
	.string "TEAM GALACTIC runs it now, but it\n"
	.string "still works.$"

MtMoon_B2F_Text_Grunt1Intro::
	.string "You're not one of us. Get lost or\n"
	.string "get hurt!$"

MtMoon_B2F_Text_Grunt1Defeat::
	.string "Urgh! Not again!$"

MtMoon_B2F_Text_Grunt1PostBattle::
	.string "I only joined TEAM YELL for the\n"
	.string "money…$"

MtMoon_B2F_Text_Grunt2Intro::
	.string "We, TEAM ROCKET, still dig in the\n"
	.string "YELL MINE!\p"
	.string "TEAM YELL can scream all they\n"
	.string "want!$"

MtMoon_B2F_Text_Grunt2Defeat::
	.string "I'm gonna be in so much trouble…$"

MtMoon_B2F_Text_Grunt2PostBattle::
	.string "You'd make a great grunt. Ever\n"
	.string "thought about it?$"

MtMoon_B2F_Text_Grunt3Intro::
	.string "I guard this place for PIERS.\n"
	.string "Prepare yourself!$"

MtMoon_B2F_Text_Grunt3Defeat::
	.string "Retreat! Retreat!$"

MtMoon_B2F_Text_Grunt3PostBattle::
	.string "Don't tell PIERS I lost to you.$"

MtMoon_B2F_Text_Grunt4Intro::
	.string "Hand over your POKéMON. Orders\n"
	.string "from PIERS!$"

MtMoon_B2F_Text_Grunt4Defeat::
	.string "How can a kid be this strong?!$"

MtMoon_B2F_Text_Grunt4PostBattle::
	.string "Word is you're GIOVANNI's new\n"
	.string "star. Is that true?$"

MtMoon_B2F_Text_YouWantDomeFossil::
	.string "Do you want the {STR_VAR_1}?$"

MtMoon_B2F_Text_YouWantHelixFossil::
	.string "Do you want the {STR_VAR_1}?$"

MtMoon_B2F_Text_ObtainedHelixFossil::
	.string "Obtained the {STR_VAR_1}!$"

MtMoon_B2F_Text_ObtainedDomeFossil::
	.string "Obtained the {STR_VAR_1}!$"

