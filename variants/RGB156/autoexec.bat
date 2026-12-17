if $rebootReason==0 then led_dimmer 50
startDriver SM16703P
SM16703P_Init 63 RGB
SM16703P_Start
startDriver PixelAnim
startDriver httpButtons
setButtonEnabled 0 1
setButtonLabel 0 "Pixely a segmenty"
setButtonCommand 0 "*/api/lfs/pixely.html"
