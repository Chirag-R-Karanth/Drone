# Run from the repository root. Base R only.
dir.create("results", showWarnings=FALSE)
dt <- .005
t <- (0:1600)*dt
rad <- pi/180
roll <- 20*sin(pi*t/2)
pitch <- 12*sin(pi*t)
dr <- 10*pi*cos(pi*t/2)
dp <- 12*pi*cos(pi*t)
set.seed(42)
noise <- function(sd) rnorm(length(t),sd=sd)
x <- sin(pitch*rad)+noise(.018)
y <- sin(roll*rad)*cos(pitch*rad)+noise(.018)
z <- cos(roll*rad)*cos(pitch*rad)+noise(.018)
z[t>3 & t<3.4] <- z[t>3 & t<3.4]+.6
gx <- dr+noise(.35)+.4
gy <- dp*cos(roll*rad)+noise(.35)
gz <- -dp*sin(roll*rad)+noise(.35)
accepted <- x*x+y*y+z*z>.81 & x*x+y*y+z*z<1.21
ar <- atan2(y,z)/rad
ap <- atan2(x,sqrt(y*y+z*z))/rad
r <- p <- numeric(length(t))
for(i in 2:length(t)){
  a <- r[i-1]*rad
  b <- p[i-1]*rad
  rp <- r[i-1]+dt*(gx[i]+(sin(a)*gy[i]+cos(a)*gz[i])*tan(b))
  pp <- p[i-1]+dt*(cos(a)*gy[i]-sin(a)*gz[i])
  k <- if(accepted[i]) dt/(.45+dt) else 0
  r[i] <- rp+k*(ar[i]-rp)
  p[i] <- pp+k*(ap[i]-pp)
}
rmse <- function(e) sqrt(mean(e^2))
print(c(roll_RMSE_deg=rmse(r-roll),pitch_RMSE_deg=rmse(p-pitch)))
stopifnot(rmse(r-roll)<1,rmse(p-pitch)<1,all(!accepted[t>3 & t<3.4]))
write.csv(data.frame(t,roll,pitch,x,y,z,gx,gy,gz,accepted,r,p),
          "results/fusion.csv",row.names=FALSE)
pdf("results/fusion.pdf",width=10,height=6)
par(mfrow=c(2,1),mar=c(4,4,2,1))
for(axis in c("Roll","Pitch")){
  v <- if(axis=="Roll") cbind(ar,roll,r) else cbind(ap,pitch,p)
  colors <- c("#b0bbca","#0b3755","#dd502c")
  matplot(t,v,type="l",lty=c(1,1,2),lwd=c(1,3,2),col=colors,
          main=axis,xlab="Time (s)",ylab="Degrees")
  legend("topright",c("Gravity","True","Fused"),col=colors,lty=c(1,1,2),horiz=TRUE,bty="n")
}
dev.off()
